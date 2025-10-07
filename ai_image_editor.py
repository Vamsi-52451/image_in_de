import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from PIL import Image, ImageTk
import os
import io

class ImageEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Image Editor (Crop + Compress + Resize Info)")
        self.root.geometry("1000x800")

        self.image_path = None
        self.image = None
        self.tk_image = None
        self.start_x = None
        self.start_y = None
        self.rect = None

        # --- UI Elements ---
        self.label = tk.Label(root, text="Upload an Image", font=("Arial", 16))
        self.label.pack(pady=10)

        self.canvas = tk.Canvas(root, width=800, height=500, bg="lightgray")
        self.canvas.pack()

        self.info_label = tk.Label(root, text="", font=("Arial", 12))
        self.info_label.pack(pady=10)

        # --- Resize Inputs ---
        resize_frame = tk.Frame(root)
        resize_frame.pack(pady=5)

        tk.Label(resize_frame, text="New Width (px):").grid(row=0, column=0)
        self.width_entry = tk.Entry(resize_frame, width=6)
        self.width_entry.grid(row=0, column=1, padx=5)

        tk.Label(resize_frame, text="New Height (px):").grid(row=0, column=2)
        self.height_entry = tk.Entry(resize_frame, width=6)
        self.height_entry.grid(row=0, column=3, padx=5)

        tk.Button(resize_frame, text="Apply Resize", command=self.apply_resize).grid(row=0, column=4, padx=5)

        # --- Buttons ---
        self.button_frame = tk.Frame(root)
        self.button_frame.pack(pady=10)

        tk.Button(self.button_frame, text="Upload Image", command=self.upload_image).grid(row=0, column=0, padx=5)
        tk.Button(self.button_frame, text="Crop Image", command=self.enable_crop_mode).grid(row=0, column=1, padx=5)
        tk.Button(self.button_frame, text="Compress Image", command=self.compress_image).grid(row=0, column=2, padx=5)
        tk.Button(self.button_frame, text="Save Image", command=self.save_image).grid(row=0, column=3, padx=5)

    # --- Upload image ---
    def upload_image(self):
        path = filedialog.askopenfilename(filetypes=[("Image Files", "*.jpg *.png *.jpeg")])
        if not path:
            return
        self.image_path = path
        self.image = Image.open(path)
        self.display_image()
        self.show_info("Original")

    # --- Display image on canvas ---
    def display_image(self):
        if not self.image:
            return
        resized = self.image.copy()
        resized.thumbnail((800, 500))
        self.tk_image = ImageTk.PhotoImage(resized)
        self.canvas.delete("all")
        self.canvas.create_image(400, 250, image=self.tk_image)
        self.canvas.image = self.tk_image

    # --- Show image info ---
    def show_info(self, label):
        if not self.image_path:
            return
        width, height = self.image.size
        file_size = os.path.getsize(self.image_path) / 1024 / 1024  # MB
        self.info_label.config(
            text=f"{label} → Width: {width}px | Height: {height}px | Size: {file_size:.2f} MB"
        )

    # --- Crop functionality using mouse ---
    def enable_crop_mode(self):
        if not self.image:
            messagebox.showwarning("No Image", "Please upload an image first.")
            return
        self.canvas.bind("<ButtonPress-1>", self.start_crop)
        self.canvas.bind("<B1-Motion>", self.draw_crop)
        self.canvas.bind("<ButtonRelease-1>", self.finish_crop)
        messagebox.showinfo("Crop Mode", "Click and drag on the image to crop.")

    def start_crop(self, event):
        self.start_x = event.x
        self.start_y = event.y
        if self.rect:
            self.canvas.delete(self.rect)
        self.rect = self.canvas.create_rectangle(self.start_x, self.start_y, self.start_x, self.start_y, outline="red", width=2)

    def draw_crop(self, event):
        self.canvas.coords(self.rect, self.start_x, self.start_y, event.x, event.y)

    def finish_crop(self, event):
        x1, y1, x2, y2 = self.canvas.coords(self.rect)
        if x1 < 0 or y1 < 0 or x2 > 800 or y2 > 500:
            messagebox.showwarning("Invalid Crop", "Crop area is out of bounds.")
            return

        img_w, img_h = self.image.size
        scale_x = img_w / 800
        scale_y = img_h / 500

        left = int(x1 * scale_x)
        top = int(y1 * scale_y)
        right = int(x2 * scale_x)
        bottom = int(y2 * scale_y)

        self.image = self.image.crop((left, top, right, bottom))
        self.display_image()
        self.show_info("Cropped")

        self.canvas.unbind("<ButtonPress-1>")
        self.canvas.unbind("<B1-Motion>")
        self.canvas.unbind("<ButtonRelease-1>")

    # --- Resize Image ---
    def apply_resize(self):
        if not self.image:
            messagebox.showwarning("No Image", "Upload an image first.")
            return
        try:
            new_w = int(self.width_entry.get())
            new_h = int(self.height_entry.get())
        except:
            messagebox.showerror("Error", "Enter valid width and height.")
            return
        self.image = self.image.resize((new_w, new_h), Image.ANTIALIAS)
        self.display_image()
        self.show_info(f"Resized ({new_w}x{new_h})")

    # --- Compress Image to target MB ---
    def compress_image(self):
        if not self.image:
            messagebox.showwarning("No Image", "Please upload or crop an image first.")
            return

        target_mb = simpledialog.askfloat("Target Size", "Enter target size in MB (e.g., 0.5):")
        if not target_mb:
            return
        target_bytes = target_mb * 1024 * 1024

        low, high = 5, 95
        best_quality = 95
        buffer = io.BytesIO()

        while low <= high:
            mid = (low + high) // 2
            buffer.seek(0)
            self.image.save(buffer, format="JPEG", quality=mid)
            size_now = buffer.tell()
            if size_now > target_bytes:
                high = mid - 1
            else:
                best_quality = mid
                low = mid + 1

        compressed_path = filedialog.asksaveasfilename(defaultextension=".jpg",
                                                       filetypes=[("JPEG", "*.jpg")])
        if not compressed_path:
            return

        with open(compressed_path, "wb") as f:
            f.write(buffer.getvalue())

        self.image_path = compressed_path
        self.image = Image.open(compressed_path)
        self.display_image()
        self.show_info(f"Compressed ~{target_mb}MB (Q={best_quality})")
        messagebox.showinfo("Success", f"Compressed image saved as {compressed_path}")

    # --- Save Image ---
    def save_image(self):
        if not self.image:
            messagebox.showwarning("No Image", "Please upload or crop an image first.")
            return
        save_path = filedialog.asksaveasfilename(defaultextension=".jpg",
                                                 filetypes=[("JPEG", "*.jpg"), ("PNG", "*.png")])
        if not save_path:
            return
        self.image.save(save_path)
        self.image_path = save_path
        self.show_info("Saved")
        messagebox.showinfo("Success", "Image saved successfully!")

# --- Run App ---
if __name__ == "__main__":
    root = tk.Tk()
    app = ImageEditor(root)
    root.mainloop()
