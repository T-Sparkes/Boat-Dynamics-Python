import dearpygui.dearpygui as dpg
from math import sin, cos
import numpy as np
from Vessel import Vessel

class Application:
	def __init__(self):

		self.boats: list[Vessel] = []

		dpg.create_context()
		dpg.create_viewport()
		dpg.setup_dearpygui()
		dpg.configure_app(docking=True, docking_space=True, init_file="dpg.ini")

		with dpg.window(label="Window"):
			dpg.add_button(label="Create", callback=self.create_callback)
			dpg.add_button(label="Delete", callback=self.delete_callback)

		with dpg.texture_registry(show=False):
			width, height, channels, data = dpg.load_image("boatBlur.png")
			dpg.add_static_texture(width=width, height=height, default_value=data, tag="texture_tag")

		with dpg.window(label="Main Plot"):
			with dpg.plot(label="Line Series", height=-1, width=-1, equal_aspects=True, tag="mainPlot",):
				dpg.add_plot_axis(dpg.mvXAxis, label="x")
				dpg.add_plot_axis(dpg.mvYAxis, label="y", tag="y_axis")

	def create_callback(self):
		self.boats.append(Vessel())

	def delete_callback(self):
		boat = self.boats.pop()
		boat.destoryVisuals()

	def Run(self):
		dpg.show_viewport()
		while dpg.is_dearpygui_running():
 			
			dt = dpg.get_delta_time()
			for boat in self.boats:
				boat.update(dt)

			dpg.render_dearpygui_frame()
		dpg.save_init_file("dpg.ini")
		dpg.destroy_context()

Application().Run()
