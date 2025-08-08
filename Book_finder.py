import requests
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from io import BytesIO
import webbrowser


def search_books():
    query = search_var.get().strip()
    if not query:
        messagebox.showerror("Error", "Please enter a search term.")
        return
    
    
    for widget in results_frame.winfo_children():
        widget.destroy()

    url = f"https://www.googleapis.com/books/v1/volumes?q={query}"
    try:
        response = requests.get(url)
        data = response.json()

        if "items" not in data:
            messagebox.showinfo("No Results", "No books found for your search.")
            return

        for idx, item in enumerate(data["items"][:5]):  
            volume_info = item.get("volumeInfo", {})
            title = volume_info.get("title", "No title available")
            authors = ", ".join(volume_info.get("authors", ["Unknown Author"]))
            publisher = volume_info.get("publisher", "Unknown Publisher")
            description = volume_info.get("description", "No description available")[:200] + "..."
            preview_link = volume_info.get("previewLink", "")

            
            thumbnail_url = volume_info.get("imageLinks", {}).get("thumbnail")
            if thumbnail_url:
                img_data = requests.get(thumbnail_url).content
                img = Image.open(BytesIO(img_data))
                img = img.resize((80, 120))
                photo = ImageTk.PhotoImage(img)
            else:
                photo = None

            
            book_frame = ttk.Frame(results_frame, padding=5)
            book_frame.grid(row=idx, column=0, sticky="w")

            
            if photo:
                img_label = tk.Label(book_frame, image=photo)
                img_label.image = photo  
                img_label.grid(row=0, column=0, rowspan=4, padx=5)

            
            ttk.Label(book_frame, text=title, font=("Arial", 12, "bold")).grid(row=0, column=1, sticky="w")
            ttk.Label(book_frame, text=f"Author(s): {authors}").grid(row=1, column=1, sticky="w")
            ttk.Label(book_frame, text=f"Publisher: {publisher}").grid(row=2, column=1, sticky="w")
            ttk.Label(book_frame, text=description, wraplength=400).grid(row=3, column=1, sticky="w")

            
            if preview_link:
                preview_btn = ttk.Button(book_frame, text="Preview Book", command=lambda url=preview_link: webbrowser.open(url))
                preview_btn.grid(row=4, column=1, pady=5, sticky="w")

    except Exception as e:
        messagebox.showerror("Error", f"Failed to fetch data: {e}")


root = tk.Tk()
root.title("📚 Book Finder App")
root.geometry("600x500")


search_var = tk.StringVar()
search_frame = ttk.Frame(root, padding=10)
search_frame.pack(fill="x")

search_entry = ttk.Entry(search_frame, textvariable=search_var, width=40)
search_entry.pack(side="left", padx=(0, 5))
search_btn = ttk.Button(search_frame, text="Search", command=search_books)
search_btn.pack(side="left")


canvas = tk.Canvas(root)
scrollbar = ttk.Scrollbar(root, orient="vertical", command=canvas.yview)
scrollable_frame = ttk.Frame(canvas)

scrollable_frame.bind(
    "<Configure>",
    lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
)

canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)

results_frame = scrollable_frame
canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

root.mainloop()
