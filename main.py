import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image
import os

img = None
file_path = None

def upload_file():
    global img, file_path
    file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg;*.png;*.jpeg")])
    if file_path:
        img = Image.open(file_path)
        file_label.config(text=f"Uploaded: {os.path.basename(file_path)}")
        size_label.config(text=f"Current Size: {os.path.getsize(file_path)/(1024*1024):.2f} MB")
        width_entry.delete(0, tk.END)
        height_entry.delete(0, tk.END)
        width_entry.insert(0, img.width)
        height_entry.insert(0, img.height)

def adjust_and_save():
    global img
    if not img:
        messagebox.showerror("Error", "Upload an image first!")
        return

    try:
        target_mb = float(mb_entry.get())
        new_width = int(width_entry.get())
        new_height = int(height_entry.get())
    except:
        messagebox.showerror("Error", "Enter valid numbers!")
        return

    output_path = filedialog.asksaveasfilename(defaultextension=".jpg", filetypes=[("JPEG Image", "*.jpg")])
    if not output_path:
        return

    # Resize to user-specified dimensions
    resized_img = img.resize((new_width, new_height))

    # Iterative compress to reach target MB ±0.05
    quality = 95
    resized_img.save(output_path, quality=quality, optimize=True)
    actual_size = os.path.getsize(output_path)/(1024*1024)

    while (actual_size - target_mb) > 0.05 and quality > 5:
        quality -= 5
        resized_img.save(output_path, quality=quality, optimize=True)
        actual_size = os.path.getsize(output_path)/(1024*1024)

    size_label.config(text=f"Saved Size: {actual_size:.2f} MB")
    dim_label.config(text=f"Saved Dimensions: {new_width} x {new_height}")
    messagebox.showinfo("Done", f"Saved as {os.path.basename(output_path)}\n"
                                f"Size: {actual_size:.2f} MB\n"
                                f"Dimensions: {new_width} x {new_height}")

# GUI
root = tk.Tk()
root.title("Exact MB & Dimension Adjuster")

tk.Button(root, text="Upload Image", command=upload_file).pack(pady=10)
file_label = tk.Label(root, text="No File Uploaded", fg="red")
file_label.pack()
size_label = tk.Label(root, text="Current Size: 0 MB")
size_label.pack()

tk.Label(root, text="Width (px):").pack()
width_entry = tk.Entry(root)
width_entry.pack()
tk.Label(root, text="Height (px):").pack()
height_entry = tk.Entry(root)
height_entry.pack()

tk.Label(root, text="Target Size (MB):").pack()
mb_entry = tk.Entry(root)
mb_entry.pack()

tk.Button(root, text="Adjust & Save", command=adjust_and_save).pack(pady=10)

dim_label = tk.Label(root, text="Saved Dimensions: 0 x 0")
dim_label.pack()

root.mainloop()
