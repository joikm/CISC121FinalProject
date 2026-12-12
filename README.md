# CISC121FinalProject

DEMO Link: https://youtu.be/VlrYQehZF-0 

# Project description

Pantry Recipes is a Python desktop app that helps you decide what to bake with the ingredients you already have. Select ingredients from your pantry, then search for cookies, brownies, cheesecakes, and muffins. The app puts recipes that need the fewest additional ingredients first, so you can quickly see what you are already able to bake or what you’d need to buy.

The recipe detail page also lets you switch up the portion sizes. You are able to move the batch yield slider to change how many servings you want to make. The app recalculates the measurements live to match what serving size you want so you don't have to calculate anything yourself.

# Features
- **Ingredient search** with a live recipe count as you check and uncheck ingredients
- **Ranked results** that show what’s ready to bake and which ingredients you still need
- **Scrollable recipe cards** with photos and a **View recipe** button
- **Recipe details** with measurements, numbered instructions, and a batch yield slider for recipes with scalable quantities
- **Clear all** to reset the ingredient selections, recipe count, and search results

# Installation instructions
**Requirements:** Python 3.10 or newer (Tkinter is included with the standard Python installer on Windows and macOS; on Linux you may need `sudo apt install python3-tk`).

1. Download the repository as a ZIP from GitHub and extract it, or clone it
2. Make sure these are all in the **same folder**:
- `main.py`
- `recipes.json`
- `image` (folder containing the recipe photos)
3. No third-party packages are required since everything uses the Python standard library

# Steps to run the application
Open and run `main.py`:
1. Check the ingredients you have and click **Search**
2. Browse the results and select **View recipe**
3. Drag the **Batch yield** slider to see the measurements change
4. Click **Back** to return to the results or **Clear all** to start a new search

# Lessons Learned
1. I learned how to connect Tkinter widgets to Python functions so the interface responds to user actions
2. I learned how to use JSON files to let me link data to my code
3. I learned how to use sets to compare pantry ingredients with recipe requirements and sort results

# Opportunities
- Enhanced the visuals of the app a bit more
- Add a shopping list that collects the missing ingredients for selected recipes
- Let users save their pantry selections between sessions

# Wins
I’m most proud of figuring out how to turn a static ingredient list into an interactive scaling tool. I’m also very proud of being able to bring the search, photo cards, and recipe details together in the exact layout that I had originally had planned for my project.
