import json
from pathlib import Path
from fractions import Fraction
import tkinter as tk
from tkinter import ttk, messagebox

#find recipes.json beside the Python file
recipes_path = Path(__file__).with_name("recipes.json")

try:
    #load the recipe list once when the app starts
    with recipes_path.open(encoding="utf-8") as file:
        recipes = json.load(file)
except (FileNotFoundError, json.JSONDecodeError) as error:
    raise SystemExit(f"Could not load {recipes_path.name}: {error}")

#load a photo from the requested recipe field and fit it inside the label
def set_recipe_photo(label, recipe, field="image"):
    filename = recipe.get(field)
    photo = None

    if filename:
        image_path = recipes_path.parent / filename
        try:
            photo = tk.PhotoImage(file=str(image_path))
            max_width = 450
            max_height = 250

            #find the smallest whole number shrink factor that fits
            width_factor = (photo.width() + max_width - 1) // max_width
            height_factor = (photo.height() + max_height - 1) // max_height
            shrink = max(width_factor, height_factor)

            if shrink > 1:
                photo = photo.subsample(shrink, shrink)
        except tk.TclError as error:
            print(f"Could not load {image_path}: {error}")

    if photo is None:
        label.config(image="", text="Photo unavailable")
    else:
        label.config(image=photo, text="")

    #keep a reference so Python keeps image alive
    label.photo = photo

def show_search():
    detail_page.grid_remove() #hide recipe detail page
    search_page.grid() #show search page

#keep track of which recipe the slider should update
current_recipe = None

#display an exact fraction as a whole number, fraction, or mixed number
def format_amount(amount):
    whole, remainder = divmod(amount.numerator, amount.denominator)
    if remainder == 0:
        return str(whole)

    fraction = f"{remainder}/{amount.denominator}"
    return f"{whole} {fraction}" if whole else fraction

#convert a quantity from the JSON into a fraction Python can calculate with
def parse_quantity(quantity):
    if isinstance(quantity, str) and " " in quantity:
        #split a mixed number like 2 1/4 into its whole and fractional parts
        whole, fraction = quantity.split()
        return Fraction(whole) + Fraction(fraction)
    return Fraction(quantity)

def update_measurements(_slider_value=None):
    if current_recipe is None:
        return

    base = current_recipe.get("base_servings")
    amounts = current_recipe.get("amounts", {})
    #show ingredient names when the recipe has no scaling data
    if not base or not amounts:
        scale_note.config(text="Scaling unavailable for this recipe")
        ingredient_text.config(
            text="\n".join(f"• {name}" for name in current_recipe["ingredients"])
        )
        return

    servings = servings_slider.get()
    #divide the selected yield by the original yield
    multiplier = Fraction(servings) / Fraction(base)
    unit = current_recipe.get("serving_unit", "servings")
    scale_note.config(
        text=f"{servings} {unit}" #display the number of servings
    )

    lines = []
    for name in current_recipe["ingredients"]:
        if name in amounts:
            try:
                quantity, measure = amounts[name]
                #multiply the original quantity by the yield ratio
                scaled = parse_quantity(quantity) * multiplier
                lines.append(f"• {format_amount(scaled)} {measure} {name}")
            #show the ingredient name if its measurement cannot be read
            except (TypeError, ValueError):
                lines.append(f"• {name}")
        else:
            lines.append(f"• {name}")

    #join the ingredient lines into one label
    ingredient_text.config(text="\n".join(lines))

def show_recipe(recipe):
    #let the slider callback read the recipe opened here
    global current_recipe
    current_recipe = recipe
    recipe_title.config(text=recipe["name"])
    set_recipe_photo(recipe_photo, recipe, "image")

    base = recipe.get("base_servings")
    if base and recipe.get("amounts"):
        #allow batches up to twice the original yield
        servings_slider.config(state="normal", to=base * 2)
        #start the slider at the original yield
        servings_slider.set(base)
    else:
        servings_slider.config(state="disabled", to=1)
        servings_slider.set(1)

    update_measurements()

    steps = recipe.get("steps", []) #get the steps from the recipe file
    instruction_text.config( #label for instructions list
        text="\n\n".join(
            f"{number}. {step}" #number the steps & display in instructions panel
            for number, step in enumerate(steps, start=1)
        ) or "Instructions coming soon."
    )
    search_page.grid_remove() #hide search page
    detail_page.grid() #show recipe detail page

#refresh the counter when an ingredient is checked or unchecked
def update_match_count():
    pantry = {name for name, checked in choices.items() if checked.get()}

    #handle an empty ingredient selection
    if not pantry:
        match_count.set("Select ingredients to see matches")
        return

    #count each recipe once if it shares at least one selected ingredient
    count = sum(
        1 for recipe in recipes
        if pantry & set(recipe["ingredients"])
    )

    if count == 1:
        match_count.set("1 recipe matches")
    else:
        match_count.set(f"{count} recipes match")

def clear_all():
    #uncheck every ingredient
    for checked in choices.values():
        checked.set(False)

    #refresh the counter after clearing the checkboxes
    update_match_count()

    for widget in results.winfo_children():
        widget.destroy()

    #return the recipe list to the top
    results_canvas.yview_moveto(0)  

def search_recipes():
    #for each name(ingredient), check which choices are checked and add them to the pantry set if checked
    pantry = {name for name, checked in choices.items() if checked.get()} 

    #handle an empty ingredient selection
    if not pantry:
        messagebox.showwarning(
            "No ingredients selected",
            "Select at least one ingredient before searching.",
            parent=root,
        )
        return

    #clear old cards before displaying matches
    for widget in results.winfo_children():
        widget.destroy()

    matches = [] #create matches list to store recipes that match the pantry ingredients
    for recipe in recipes: #go through recipes in json & check if any of the ingredients are in the pantry
        required = set(recipe["ingredients"]) 
        if pantry & required: #check if pantry ingredients are in required ingredients & find missing ingredients
            missing = sorted(required - pantry) 
            matches.append((recipe, missing))

    #sort matches by number of missing ingredients and then by recipe name (case insensitive)
    matches.sort(key=lambda match: (len(match[1]), match[0]["name"].casefold())) 

    if not matches: #if there are no matches, display a message and return
        ttk.Label(results, text="No matches. Select more ingredients and search again.").grid(
            row=0, column=0, columnspan=3, sticky="w"
        )
        return

    for index, (recipe, missing) in enumerate(matches): #create label frames for each recipe card in the matches list
        row, column = divmod(index, 3) 
        card = ttk.LabelFrame(results, text=recipe["name"], padding=10, style="Recipe.TLabelframe")
        card.grid(row=row, column=column, padx=5, pady=5, sticky="nsew")

        #add the recipe photo above the match summary
        card_photo = ttk.Label(card, anchor="center") 
        card_photo.pack(fill="x") 
        set_recipe_photo(card_photo, recipe, "image") 

        if missing: #display the missing ingredients
            summary = f"Need {len(missing)} more: {', '.join(missing)}"
        else:
            summary = "Ready to bake"

        #create a label for the summary of missing ingredients or readiness to bake
        summary_style = "Recipe.TLabel" if missing else "Ready.TLabel"
        
        ttk.Label(
            card,
            text=summary,
            style=summary_style,
            wraplength=155,
        ).pack(anchor="w", pady=(8, 10))

        ttk.Button( #button for viewing recipe
            card,
            text="View recipe",
            #capture this card's recipe for the button click
            command=lambda selected_recipe=recipe: show_recipe(selected_recipe),
        ).pack(fill="x")

    #let Tkinter lay out the new recipe cards before scrolling
    results.update_idletasks()
    #return the recipe list to the top
    results_canvas.yview_moveto(0)
    results_canvas.configure(background=cream)
    
root = tk.Tk() #create the main application window
cream = "#FAF4E8"
white = "#FFFFFF"
ink = "#37261E"
brown = "#8A412D"

root.configure(background=cream)

#set up colors and fonts for the themed widgets
style = ttk.Style(root)
style.theme_use("clam") #lets ttk use custom button colors on Windows.

style.configure("TFrame", background=cream)
style.configure("TLabel", background=cream, foreground=ink,
                font=("Segoe UI", 10))
style.configure("TLabelframe", background=cream)
style.configure("TLabelframe.Label", background=cream, foreground=ink,
                font=("Segoe UI", 10, "bold"))
style.configure("TCheckbutton", background=cream, foreground=ink,
                font=("Segoe UI", 10))

style.configure("Title.TLabel", font=("Georgia", 26, "bold"))

style.configure("Accent.TButton", background=brown, foreground=white,
                font=("Segoe UI", 10, "bold"), padding=(18, 8))
style.map("Accent.TButton", background=[("active", "#703423")])

style.configure("Recipe.TLabelframe", background=white)
style.configure("Recipe.TLabelframe.Label", background=white,
        foreground=ink, font=("Segoe UI", 10, "bold"))
style.configure("Recipe.TLabel", background=white, foreground=ink)
style.configure("Ready.TLabel", background=white, foreground="#286140",
        font=("Segoe UI", 10, "bold"))

root.title("Pantry Recipes")
root.minsize(650, 460)
root.columnconfigure(0, weight=1)
root.rowconfigure(0, weight=1)

#search page
search_page = ttk.Frame(root, padding=20)
search_page.grid(row=0, column=0, sticky="nsew")
search_page.columnconfigure(0, weight=1)

#title for the search page
ttk.Label(search_page, text="Pantry Recipes", style="Title.TLabel").grid(
    row=0, column=0, sticky="w", pady=(0, 12)
)

#label for ingredients box
ingredient_box = ttk.LabelFrame(search_page, text="Ingredients", padding=10)
ingredient_box.grid(row=1, column=0, sticky="ew")

#create a sorted list of unique ingredient names from the recipes
ingredient_names = sorted(
    {name for recipe in recipes for name in recipe["ingredients"]}
)

#store one checkbox variable per ingredient
choices = {}

for index, name in enumerate(ingredient_names):
    choices[name] = tk.BooleanVar(value=False)
    row, column = divmod(index, 3)
    ingredient_box.columnconfigure(column, weight=1)
    ttk.Checkbutton(ingredient_box, text=name, variable=choices[name], command=update_match_count).grid(
        row=row, column=column, sticky="w", padx=8, pady=4
    )

#connect the counter label to text the app can update
match_count = tk.StringVar(value="Select ingredients to see matches")

search_controls = ttk.Frame(search_page)
search_controls.grid(row=2, column=0, sticky="ew", pady=12)
search_controls.columnconfigure(0, weight=1)

ttk.Label(search_controls, textvariable=match_count).grid(
    row=0, column=0, sticky="w"
)

ttk.Button(search_controls, text="Clear all", command=clear_all).grid(
    row=0, column=1, padx=8
)

ttk.Button(
    search_controls,
    text="Search",
    command=search_recipes,
    style="Accent.TButton",
).grid(row=0, column=2)

results_area = ttk.Frame(search_page)
results_area.grid(row=3, column=0, sticky="nsew")
results_area.rowconfigure(0, weight=1)
results_area.columnconfigure(0, weight=1)

#create the visible area for the scrolling recipe cards
results_canvas = tk.Canvas(results_area, height=250, highlightthickness=0, background=cream)
results_canvas.grid(row=0, column=0, sticky="nsew")

scrollbar = ttk.Scrollbar(
    results_area, orient="vertical", command=results_canvas.yview
)
scrollbar.grid(row=0, column=1, sticky="ns")
#update the scrollbar thumb when the canvas moves
results_canvas.configure(yscrollcommand=scrollbar.set)

#search still puts the recipe cards inside `results`.
results = ttk.Frame(results_canvas)
results_window = results_canvas.create_window((0, 0), window=results, anchor="nw")

for column in range(3):
    results.columnconfigure(column, weight=1, uniform="cards")

#recalculate how far the canvas can scroll when the cards change size
def update_scroll_region(event):
    results_canvas.configure(scrollregion=results_canvas.bbox("all"))

#make the recipe grid fill the width of the canvas
def resize_results(event):
    results_canvas.itemconfigure(results_window, width=event.width)

results.bind("<Configure>", update_scroll_region)
results_canvas.bind("<Configure>", resize_results)

#details of recipe pages
detail_page = ttk.Frame(root, padding=20)
detail_page.grid(row=0, column=0, sticky="nsew")
detail_page.columnconfigure(0, weight=1)
detail_page.columnconfigure(1, weight=2)

ttk.Label(detail_page, text="Pantry Recipes", style="Title.TLabel").grid(
    row=0, column=0, sticky="w"
)
ttk.Button(detail_page, text="Back", command=show_search).grid(
    row=0, column=1, sticky="e"
)

recipe_photo = ttk.Label(detail_page, anchor="center")
recipe_photo.grid(row=1, column=0, columnspan=2, sticky="ew", pady=12)

recipe_title = ttk.Label(detail_page, style="Title.TLabel")
recipe_title.grid(row=2, column=0, columnspan=2, sticky="w", pady=(0, 12))

ingredients_panel = ttk.LabelFrame(detail_page, text="Ingredients", padding=10)
ingredients_panel.grid(row=3, column=0, sticky="nsew", padx=(0, 8))

instructions_panel = ttk.LabelFrame(detail_page, text="Instructions", padding=10)
instructions_panel.grid(row=3, column=1, sticky="nsew", padx=(8, 0))

#place the batch yield control above the ingredient list
servings_slider = tk.Scale(
    ingredients_panel,
    label="Batch yield",
    from_=1,
    to=24,
    resolution=1,
    orient="horizontal",
)
servings_slider.pack(fill="x", pady=(0, 6))
#recalculate measurements when the user releases the mouse button
servings_slider.bind("<ButtonRelease-1>", update_measurements)

scale_note = ttk.Label(ingredients_panel)
scale_note.pack(anchor="w", pady=(0, 8))

ingredient_text = ttk.Label(ingredients_panel, justify="left")
ingredient_text.pack(anchor="w")
instruction_text = ttk.Label(instructions_panel, justify="left", wraplength=330)
instruction_text.pack(anchor="w")

#hide the detail page until the user opens a recipe
detail_page.grid_remove()
#keep the window open and handle user events
root.mainloop()