# ATF150X rev2 enclosure

![Assembled programmer](renders/hero.png)

[Lid underside](renders/underside.png) · [Ribbon cable](renders/ribbon.png) · [Exploded assembly](renders/exploded.png) · [Ports](renders/ports.png) · [Top](renders/top.png) · [Socket access](renders/socket.png) · [Boards](renders/boards.png)

The two printed parts enclose a standard [Arduino Leonardo Rev3d](https://docs.arduino.cc/hardware/leonardo/) and the [rev2 shield](../pcb/atf150X-programmer/atf150X-programmer.kicad_pcb). The shell measures 88.58 × 68.54 × 29.6 mm excluding screw heads. The Leonardo rests on four supports with tapered pins in its 3.2 mm holes. Four stops over the matching shield holes limit upward movement. This leaves the connectors to set the board spacing. The case screws sit outside both PCBs.

## Check your stack before printing

This is an untested first fit. All dimensions below are in millimetres. Measure the boards fully seated, with power disconnected. Adjust the first lines of [programmer.scad](programmer.scad) if needed.

| Parameter | Default | What to check |
|---|---:|---|
| stack | 12.6 | From the Leonardo PCB top surface to the shield PCB top surface. Includes the shield laminate. Check clearance over the DC jack and ICSP pins. |
| socket_height | 8.5 | From the shield PCB top surface to the PLCC rim. The outer lid face is at this height. |
| cap_height | 5 | From the shield surface to the tallest decoupling capacitor. |
| headroom | 5.5 | The 3 mm lid leaves 0.5 clearance above the capacitors and 0.2 with the shield lifted against its stops. |
| play | 0.3 | Gap above the shield at the four stops. The lid must seat freely. |
| rim_height | 1.6 | The lid rim projects into the base along all four walls and clears the screw posts. |
| rim_gap | 0.25 | Clearance per side. Increase slightly if the printed lid binds. |
| rim_wall | 1.4 | Rim thickness before the 0.4 lead-in chamfer. |
| peg | 2.65 | Locator diameter for 3.2 holes. Trim any first-layer or extrusion bulges. |
| pilot | 2.6 | Blind pilot diameter, 10 deep. Test on a scrap boss if tuning for your printer. |

The Leonardo underside is 4.5 above the inside floor. Check solder tails, particularly at the power jack. The 26 × 26 opening over U4 widens towards the outside. The socket rim sits flush with the lid at the default stack height. Measure the stack before printing since an extra 0.3 of height takes up all the travel at the stops. The USB and DC openings are 17 × 10 and 12.8 × 13.8 respectively. Their faces are recessed roughly 8 from the outside wall. Check molded plug widths. Reset is accessible with the shield removed.

## Six-conductor ribbon cable

Fit a straight unshrouded 2×3 male header at J1 on 2.54 mm pitch. The rev2 KiCad footprint is named PinSocket. Use its existing pad positions and net assignments. The enclosure assumes a 2.54 high insulator and 6 exposed pin length.

The lid opening is 16 × 12 with a 10 wide cable passage extending 10.5 from the header centre in either direction. The [example female IDC socket](https://www.cablesonline.com/62feidc2pico.html) measures 12.1 × 6 × 10.5. The render includes an illustrative strain relief. Check the maximum width including latches, key and strain relief on your actual plug. The nearest resistor is about 8.9 from the header centre on the PLCC side. Adjust idc_width, idc_depth, ribbon_width and ribbon_span in OpenSCAD if needed.

The header is unkeyed. Check continuity to pad 1 (TDI) and the supply pins before applying power. The red stripe in the render assumes conductor 1 runs to TDI. The two reliefs allow different cable folds, not reversed polarity.

## Print and assemble

Open [the multicolor 3MF](ATF150X-rev2-enclosure.3mf) **as a project** in PrusaSlicer. Expand Base and Lid in the object list to see the four aligned parts. Tool 1 prints the navy shell, tool 2 the ivory lid and tool 3 both orange-red accents. Remap the parts to match your loaded tools. Keep the accent volumes attached to their parent objects.

The project uses the Original Prusa XL 5T Input Shaper profile with 0.4 mm nozzles, Prusament PLA, 0.20 mm STRUCTURAL layers and four perimeters. Verify materials and tool assignments before printing. For single-color printing use the individual STLs and optional paint below.

1. Print [base.stl](stl/base.stl) bottom down and [lid.stl](stl/lid.stl) outer face down, as exported. Suggested starting point is PETG, 0.4 nozzle, 0.2 layers and four walls. The port roofs bridge up to 17. Use local supports there if required. For the orange stripe change filament at base Z = 25.4, or 1.2 below the seam after adjusting heights.
2. Clean the four pilot holes and tap M3 × 0.5 to at least 7 usable depth. Clear chips before installing electronics. The lid has no text. Optionally paint the recessed triangle and stripes. Set engrave=false for a plain face.
3. Test the lid on the empty base. The chamfer should guide the rim inside without force. Seat the Leonardo on all four pins, then fit the shield straight down. Confirm the plugs insert fully. Check the lid rests on the case rim under its own weight with no pressure on capacitors or boards.
4. Fit four M3 × 8 button-head machine screws (head diameter up to 6.2) and snug by hand. The 1.8 thick seats give about 6.2 of engagement. Do not use the screws to force the lid down.
5. The triangle marks the PLCC pin 1 edge. J1 uses the custom rev2 pinout. Viewed from above with the vents on the right, the upper row is TDI, TMS, TCK and the lower row is +5V, TDO, GND. Disconnect power before changing devices.

## Rebuild

Open the SCAD file and choose assembly or exploded for clearance previews. Select base or lid and render with F6 before STL export. The preview includes simplified board outlines and sockets. Run `sh export.sh` with OpenSCAD installed to regenerate both STLs and the Blender helper meshes. Run `python3 make_3mf.py` to rebuild the multicolor project using the existing 3MF preset or a PrusaSlicer profile exported to `work/xl.ini`. For a plain face export directly from OpenSCAD.

Run `blender -b --factory-startup -P render.py` from this directory after export. Blender 4.5 uses Cycles with OptiX when available and saves the assembled scene in `work/programmer.blend`. The renderer assumes the default dimensions and engraved face. It imports the printable surfaces, reads front copper segments from KiCad and adds illustrative component models, hardware and finishes. Component heights, board finishes and the Leonardo population are approximations. The accent band and lid markings are separate filament volumes in the 3MF.
