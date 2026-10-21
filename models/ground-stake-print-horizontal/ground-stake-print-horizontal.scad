// =====================================================================
// Ground Stake, horizontal print, parametric
// (ground-stake-print-horizontal.scad)  v1
// Prints lying on its side. No supports.
// Derivative of Cobo's "Configurable Spike" (CC BY-NC), by way of
// Prisant Labs' Customizable Ground Stake (Vertical Print).
//
// WHY LYING DOWN
//   Standing up, every layer boundary runs square across the spike, so
//   bending pulls straight on the layer bonds. Lying down, the spike's
//   length runs in the layer plane, and bending is carried along the
//   extrusions whichever way it is pushed. The point is drawn in the
//   layer plane too, so it can be sharp.
//
// HOW IT STAYS SUPPORT FREE
//   Every cross section shares one flat bottom on the bed, and no face
//   leans out more than 40 degrees from vertical. A square post gets a
//   square plug. A round tube gets a round plug trimmed flat underneath,
//   at the point where the circle's overhang would pass 40 degrees. It
//   stays round over 260 degrees of the circle, and the flat sits on the
//   bed. Where a section is too small for its trimmed circle to reach
//   the bed, as at the lead-in and the point, its sides run down to the
//   bed along 40 degree tangents instead.
//
// TRADE-OFFS
//   - A round plug touches the tube wall over 260 of its 360 degrees.
//     The flat leaves a gap along the bottom of the tube.
//   - The collar is flush underneath, so it stops the tube on the top
//     and sides only.
//   - The section is solid: no spines and no flutes.
//   - The point sits at the bed plane, so the spike is a wedge and may
//     steer slightly toward its flat side when driven.
//   - First-layer squish lands on the plug's flat. Compensate for
//     elephant foot in the slicer, or add it to Fit_clearance.
//
// PRINT NOTES
//   Material : PETG or ASA outdoors. PLA softens in sun, goes brittle.
//   Infill   : the section is solid, so infill matters. Use 25 to 40
//              percent gyroid, or more perimeters and less infill.
//   Adhesion : the footprint is long and flat, so a brim is rarely
//              needed.
//
// LIBRARIES
//   None. Plain OpenSCAD 2021.01 or later.
// =====================================================================

/* [Fit] */
// What the spike plugs into
Connector_shape = "square"; // [square:Square post, circle:Round tube]
// mm. Across the flats for a square post, the diameter for round tube. Measure the INSIDE of the tube.
Connector_size = 15; // [4:0.05:120]
// mm. How far the connector reaches into the post or tube.
Connector_depth = 15; // [4:0.05:80]
// mm. Shrinks the connector alone for a slip fit. 0.2 to 0.4 suits most tubing.
Fit_clearance = 0; // [0:0.01:3]
// mm. Chamfer on the leading end so the connector starts into a tube easily. It chamfers the top and sides. The bed side stays flat.
Lead_in_chamfer = 0.8; // [0:0.05:8]

/* [Spike] */
// mm. Total length from the underside of the collar to the point, collar included.
Spike_length = 107; // [24:0.05:400]
// mm. Straight section between the collar and the start of the taper.
Spike_base_length = 5; // [0:0.05:60]
// mm. Width and height of the point. Under 1.5 is fragile on a 0.4 nozzle.
Tip_diameter = 2; // [0.4:0.05:30]

/* [Grip] */
// Rings that stand proud of the connector and bite the tube wall. 0 turns them off. They stand proud on the top and sides. The bed side stays flat.
Grip_rings = 0; // [0:1:8]
// mm. How far each ring stands proud, per side. The rings come out twice this, minus Fit_clearance, wider than the tube.
Grip_ring_height = 0.3; // [0:0.01:3]
// mm. Thickness of each ring, measured along the spike.
Grip_ring_thickness = 1.6; // [0.4:0.05:15]
// mm. Hole through the connector for a screw or nail through the tube wall. 0 turns it off. It runs straight up in the print, so it needs no support.
Screw_hole = 0; // [0:0.05:20]

/* [Collar] */
// mm. Thickness of the collar plate that stops against the end of the post or tube.
Collar_thickness = 2; // [0.4:0.05:20]
// mm. How far the collar stands proud of the connector, on the top and sides. It is flush with the bed underneath.
Collar_lip = 1; // [0:0.05:20]

/* [Printing] */
// Facets on the round plug and the screw hole. Higher is smoother and slower to render.
Roundness = 64; // [8:1:256]

/* [Hidden] */
$fn = Roundness;
// Steepest overhang any face may have, in degrees from vertical. The
// usual limit is 45. 40 leaves margin for the taper and for slicers.
Overhang_limit = 40;
Weld = 0.05;  // overlap where two slabs meet, so they fuse into one solid

// ---- derived -------------------------------------------------------
// Every section is drawn with x as its height above the bed and y across
// the stake. A trimmed circle stands (1 + sin(limit)) / 2 as tall as it
// is wide.
Is_round    = (Connector_shape == "circle");
Plug        = Connector_size - Fit_clearance;
Ratio       = Is_round ? (1 + sin(Overhang_limit)) / 2 : 1;
Plug_h      = Plug * Ratio;
Base_h      = Connector_size * Ratio;
Collar_w    = Plug + 2 * Collar_lip;
Collar_h    = Plug_h + Collar_lip;
Taper       = Spike_length - Collar_thickness - Spike_base_length;
Lead_w      = Plug - 2 * Lead_in_chamfer;
Lead_h      = Plug_h - Lead_in_chamfer;
Bed_w       = Is_round ? Plug * cos(Overhang_limit) : Plug;  // bed contact across the connector
Point_angle = 2 * atan((Connector_size - Tip_diameter) / 2 / Taper);

echo(str("Section ", Connector_size, " mm wide x ", Base_h, " mm tall   bed contact ", Bed_w,
         " mm across the connector   point angle in plan ", Point_angle, " deg"));

// ---- guards --------------------------------------------------------
assert(Connector_size > 0, "Connector_size must be greater than 0.");
assert(Plug > 2, str("Fit_clearance (", Fit_clearance, ") is too large for Connector_size (", Connector_size, ")."));
assert(Lead_in_chamfer < Connector_depth / 2, "Lead_in_chamfer is too large for Connector_depth.");
assert(Lead_w > 1 && Lead_h > 0.5, str("Lead_in_chamfer (", Lead_in_chamfer, ") is too large for this connector."));
assert(Screw_hole < Plug / 2, "Screw_hole is too large for the connector.");
assert(Taper > 0,
       str("Spike_length (", Spike_length, ") is too short. It must be more than Collar_thickness + Spike_base_length = ",
           Collar_thickness + Spike_base_length, "."));
assert(Tip_diameter < Base_h,
       str("Tip_diameter (", Tip_diameter, ") must be smaller than the spike's section, ", Base_h, " mm tall."));
assert(Collar_lip > Fit_clearance / 2,
       str("Collar_lip (", Collar_lip, ") is too small to stop against the tube. Raise it above half of Fit_clearance."));

// ---- build ---------------------------------------------------------
// Built along z from the leading end, then laid down along x with the
// flat bottom of every section on the bed.
stake();

module stake() {
    rotate([0, 0, 180]) rotate([0, -90, 0])
    difference() {
        union() {
            plug();
            rings();
            slab(Collar_w, Collar_h, Collar_thickness, Connector_depth);
            spike();
        }
        // Upright in the print, so it needs no teardrop.
        if (Screw_hole > 0)
            translate([-1, 0, Connector_depth / 2])
                rotate([0, 90, 0]) cylinder(d = Screw_hole, h = Plug_h + Grip_ring_height + 2);
    }
}

// The plug, with its chamfered leading end. One hull rather than a union
// of two pieces: the shape is convex, so the hull is the same solid, and
// it has no seam for OpenSCAD 2021.01 to leave needle triangles along.
module plug() {
    hull() {
        slab(Lead_w, Lead_h, 0.01, 0);
        slab(Plug, Plug_h, Connector_depth - Lead_in_chamfer + Weld, Lead_in_chamfer);
    }
}

// Grip rings stand proud on the top and sides, and stay flush with the bed.
module rings() {
    if (Grip_rings > 0)
        for (i = [1 : Grip_rings])
            slab(Plug + 2 * Grip_ring_height, Plug_h + Grip_ring_height, Grip_ring_thickness,
                 Connector_depth * i / (Grip_rings + 1) - Grip_ring_thickness / 2);
}

// A straight base, then one taper to the point. Both ends sit on the bed,
// so the underside stays flat all the way to the point. One hull, for the
// same reason as the plug: a union of the base and the taper left needle
// triangles along their seam on 2021.01.
module spike() {
    z0 = Connector_depth + Collar_thickness;
    hull() {
        slab(Connector_size, Base_h, Spike_base_length + Weld, z0 - Weld);
        slab(Tip_diameter, Tip_diameter, 0.01, z0 + Spike_base_length + Taper - 0.01);
    }
}

// One slice of the part: a section w wide and h tall, extruded along z
// for t, starting at z.
module slab(w, h, t, z) {
    translate([0, 0, z]) linear_extrude(height = max(t, 0.01)) polygon(section(w, h));
}

// A trimmed circle for a round tube, or a rectangle for a square post.
function section(w, h) = Is_round ? round_section(w, h) : [[0, -w / 2], [h, -w / 2], [h, w / 2], [0, w / 2]];

// A circle w across whose top is at height h. The arc runs down each
// side until its overhang reaches Overhang_limit, or until it meets the
// bed if that comes first. If the arc stops above the bed, a tangent at
// Overhang_limit carries each side down to the bed, which stays inside
// any larger circle on the same centre, such as the plug around the
// lead-in.
function round_section(w, h) = let(
    r   = w / 2,
    c   = h - r,                                      // centre height above the bed
    up  = c > r * sin(Overhang_limit),                // arc stops above the bed
    a   = up ? Overhang_limit : asin(max(c, 0) / r),  // where the arc stops, past the sides
    n   = max(8, ceil(Roundness * (180 + 2 * a) / 360)),
    arc = [for (i = [0 : n]) let(t = -(90 + a) + i * (180 + 2 * a) / n) [c + r * cos(t), r * sin(t)]],
    y0  = (r - c * sin(a)) / cos(a)                   // where the tangents meet the bed
) up ? concat([[0, -y0]], arc, [[0, y0]]) : arc;
