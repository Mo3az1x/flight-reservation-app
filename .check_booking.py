import tkinter as tk
from booking import BookingPage

r = tk.Tk()
# don't call mainloop; just create the widget and inspect
p = BookingPage(r, controller=None)
children = p.winfo_children()
print('children count:', len(children))
print('children types:', [type(c).__name__ for c in children])
# If there's a top-level frame inside, list its children too
if children:
    print('first child nested types:', [type(c).__name__ for c in children[0].winfo_children()])
r.destroy()
