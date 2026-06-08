import dearpygui.dearpygui as dpg
import numpy as np
from math import sin, cos, pi

class Vessel:

    def __init__(self):
        # Model
        self.control = np.array([0.0, 0.0], dtype=float) # thurst, torque
        self.state = np.array([0, 0, 0, 0, 0, 0], dtype=float) # x, y, phi, u, v, r
        
        # Model Perameters from: https://www.sciencedirect.com/science/article/pii/S1474667017317329

        self.length      = 1.255 #m
        self.mass        = 23.8 #kg
        self.yaw_inertia = 1.76

        # Added Mass
        self.Xma = -2.0
        self.Yma = -10.0
        self.Nma = -1.0

        # Damping derivaties
        self.Xu   = -0.723
        self.Xuu  = -1.327
        self.Xuuu = -5.866 
        
        self.Yv  = -0.890
        self.Yr  = -7.250
        self.Yrv = -0.805
        self.Yvr = -0.845
        self.Yvv = -36.47
        self.Yrr = -3.450

        self.Nv  =  0.031
        self.Nr  = -1.900
        self.Nrv =  0.130
        self.Nvr =  0.080
        self.Nvv =  3.956
        self.Nrr = -0.750

        # Visualization
        self.draw_node_tag  = dpg.generate_uuid()
        self.image_tag      = dpg.generate_uuid()
        self.history_series = dpg.generate_uuid()

        self.history = [[], []]
        
        with dpg.draw_node(tag=self.draw_node_tag, parent="mainPlot"):
            # Define a square centered at (0,0) with a size of 1 unit
            s = 0.5 
            dpg.draw_image_quad(
                "texture_tag", 
                p1=[-(s * 0.75),  s],  # Top Left
                p2=[ (s * 0.75),  s],  # Top Right
                p3=[ (s * 0.75), -s],  # Bottom Right
                p4=[-(s * 0.75), -s],  # Bottom Left
                tag=self.image_tag
            )
            dpg.add_line_series(self.history[0], self.history[1], parent="y_axis", tag=self.history_series)

    def destoryVisuals(self):
        dpg.delete_item(self.image_tag)
        dpg.delete_item(self.draw_node_tag)
        dpg.delete_item(self.history_series)  
        
    def update(self, dt):

            x   = self.state[0]
            y   = self.state[1]
            phi = self.state[2]

            u   = self.state[3]
            v   = self.state[4]
            r   = self.state[5]

            max_thrust = 2.0  # Newtons
            max_torque = 0.5  # Newton-meters

            thrust = 0.0
            torque = 0.0

            if dpg.is_key_down(dpg.mvKey_W):
                thrust = max_thrust
            elif dpg.is_key_down(dpg.mvKey_S):
                thrust = -max_thrust

            if dpg.is_key_down(dpg.mvKey_A):
                torque = max_torque  
            elif dpg.is_key_down(dpg.mvKey_D):
                torque = -max_torque

            # Hydro drag (factorised)
            drag_u = u * (self.Xu + self.Xuu * abs(u) + self.Xuuu * u**2)                                                          
            drag_v = r * (self.Yr + self.Yvr * abs(v) + self.Yrr * abs(r)) + v * (self.Yv + self.Yrv * abs(r) + self.Yvv * abs(v))  
            drag_r = r * (self.Nr + self.Nvr * abs(v) + self.Nrr * abs(r)) + v * (self.Nv + self.Nrv * abs(r) + self.Nvv * abs(v))  

            # Mass and added mass
            m11 = self.mass         - self.Xma
            m22 = self.mass         - self.Yma
            m33 = self.yaw_inertia  - self.Nma

            # accel 
            u_dot = ((thrust + drag_u) / m11)  + (m22 * v * r)  / m11 # surge accel + centripetal term
            v_dot = (          drag_v  / m22)  - (m11 * u * r)  / m22 # sway accel + centripetal term
            r_dot = ((torque + drag_r) + ((m11 - m22) * u * v)) / m33 # rotational accel + munk moment?

            # Simple eular integration
            u += u_dot * dt
            v += v_dot * dt
            r += r_dot * dt

            # local to world coordinates
            x += (u * cos(phi) - v * sin(phi)) * dt
            y += (u * sin(phi) + v * cos(phi)) * dt
            phi += r * dt

            # Heading norm
            phi = phi % (2 * pi)

            self.state = np.array([x, y, phi, u, v, r])

            self.history[0].append(x)
            self.history[1].append(y)

            if len(self.history[0]) > 1000:
                self.history[0].pop(0)
                self.history[1].pop(0)

            dpg.set_value(self.history_series, self.history)
            dpg.apply_transform(self.draw_node_tag, dpg.create_translation_matrix(list(self.state[:2])) * dpg.create_rotation_matrix(-(self.state[2] + 1.5 * pi), [0, 0, -1]))