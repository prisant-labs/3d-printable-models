// Pool Skimmer Basket, parametric  (pool-skimmer-basket.scad)  v1.5
// Derivative of "Customizable round pool skimmer basket" by Nmosfet (Thingiverse thing:4795900, CC BY).
// v1.5      - Faster render on 2021.01: each row of side holes is one 2D pattern extruded once, the base holes
//             likewise, only the hole cutters are united before the cut, and circles get just enough facets
//             to stay within 0.02 mm of a true circle (Circle_facets = 0, automatic; it was 400).
//           - Customizer tidy-up: parameters sit in tabs, use Sentence_case names, and each has help text and
//             a range. Constants and derived values moved under Hidden. DETACH_BASE = 0/1 became the
//             Detachable_part dropdown ("Base" or "Rim"), and COUPON_LABEL became the Coupon_label checkbox.
//             Geometry is unchanged.
//           - Part_to_print replaces ENABLE_MAIN_BASKET and ENABLE_PART, and defaults to the basket only.
//           - Three fit-test coupons: the basket seat, the detachable part and the skimmer rim.
//           - Geometry moved into modules so the coupons reuse the basket's own primitives.
// v1.4      - Side holes are cut at exactly SIDE_HOLE_WIDTH x SIDE_HOLE_HEIGHT (v1.3's EPS overcut removed).
//           - Base seat is cut over BOTTOM_THICKNESS, so it matches the base's chamfer angle.
//           - FIT_CLEARANCE adds a radial gap between each detachable part and its seat.
//           - Base holes keep BOTTOM_HOLE_SPACING_FROM_EDGE inside the detachable base too.
//           - A nested part that would touch the basket is placed beside it instead.
//           - Guards and summary echoes added.
// v1.3      - Robust small-hole fix: add EPS tolerance on Y and Z of cutters,
//             clamp loop counts to avoid 0 or extreme values,
//             and keep using render() on the cutter union.
// v1.2      - Fixed normalization error when using small hole sizes by using render() to
//             pre-compile the cutting geometry before the difference() operation.
// v1.1      - consolidated functions and code.
//           - added side clips to hold part in place (EXPERIMENTAL - untested)
//           - added offsets for base holes

// Units are millimetres. The version notes above use the parameter names of their own version.

/* [Part] */

// What to export. Fit tests are short sections that check a fit before a full print.
Part_to_print = "Basket only"; // ["Basket only", "Basket and detachable part", "Detachable part only", "Fit test - basket seat", "Fit test - detachable part", "Fit test - skimmer rim"]

// Which end comes off. "Base" prints the basket upside down; "Rim" prints it upright.
Detachable_part = "Base"; // ["Base", "Rim"]

// With both parts exported, the part nests inside the basket only if it clears it by this much (mm).
Nested_part_min_gap = 3; // [0:0.5:20]

/* [Basket size] */

// Outer diameter at the top of the basket, not counting the rim (mm).
Top_diameter = 190; // [60:0.5:400]

// Outer diameter at the bottom of the basket (mm).
Bottom_diameter = 145; // [60:0.5:400]

// Overall height of the basket, including the rim and the base (mm).
Basket_height = 130; // [30:0.5:400]

/* [Walls and rim] */

// Thickness of the side wall (mm).
Side_thickness = 4.1; // [1:0.1:15]

// Thickness of the base (mm).
Base_thickness = 4; // [1:0.1:15]

// How far the rim sticks out past the top of the side wall (mm).
Rim_width = 10; // [2:0.5:40]

// Height of the rim (mm).
Rim_height = 6; // [1:0.5:30]

/* [Side holes] */

// Width of each side hole, measured around the basket (mm).
Side_hole_width = 2; // [0.5:0.1:20]

// Height of each side hole (mm).
Side_hole_height = 2; // [0.5:0.1:20]

// Least solid wall between neighbouring holes in a row, on the outside of the wall (mm).
Side_hole_spacing = 6; // [0.5:0.1:30]

// Solid wall between rows, and the least solid band next to the base and the rim (mm).
Side_hole_row_spacing = 6; // [0.5:0.1:30]

/* [Base holes] */

// Size of each base hole along X (mm).
Base_hole_x_size = 8; // [1:0.1:40]

// Size of each base hole along Y (mm).
Base_hole_y_size = 8; // [1:0.1:40]

// Solid strip between base holes along X (mm).
Base_hole_x_spacing = 6; // [1:0.1:40]

// Solid strip between base holes along Y (mm).
Base_hole_y_spacing = 6; // [1:0.1:40]

// Solid margin between the base holes and the edge of the base, in both modes (mm).
Base_hole_edge_margin = 3; // [0:0.1:20]

/* [Fit] */

// Gap on each side between the detachable part and its seat (mm). Print the fit tests to choose it.
Fit_clearance = 0.25; // [0:0.05:2]

// Angle of the joint between the basket and the detachable part, measured from vertical (degrees).
Interface_angle = 45; // [10:0.5:80]

/* [Fit test] */

// Height of the basket seat fit test, measured from the end where the detachable part fits (mm).
Coupon_seat_height = 10; // [2:0.5:100]

// Height of the skimmer rim fit test, measured from the rim end (mm).
Coupon_rim_height = 20; // [2:0.5:100]

// Width of the detachable base fit-test ring, measured in from the edge of its narrow face (mm).
Coupon_ring_width = 8; // [1:0.5:40]

// Engrave the fit clearance on the top face of the detachable-part fit test.
Coupon_label = true;

// Depth of the engraved label (mm).
Coupon_label_depth = 0.6; // [0.2:0.1:2]

/* [Clips (experimental)] */

// Pairs of clips that hold the detachable part in place. Untested; 0 turns them off.
Clip_pairs = 0; // [0:1:12]

// How far each clip stands out from the wall (mm).
Clip_height = 1; // [0.2:0.1:5]

// Width of each clip (mm).
Clip_width = 2; // [0.5:0.1:10]

// Distance from the joint to the clips (mm).
Clip_distance_from_interface = 1.75; // [0:0.05:10]

// How far each clip overlaps the basket wall (mm).
Clip_overlap = 0.5; // [0:0.05:5]

/* [Quality] */

// Facets on every circle. 0 picks enough to stay within 0.02 mm of a true circle; more render slower.
Circle_facets = 0; // [0:1:1000]

/* [Hidden] */

// Detachable_part as the switch the geometry uses: 1 for the base, 0 for the rim
DETACH_BASE = (Detachable_part == "Base") ? 1 : 0;

PART_CHOICES = ["Basket only", "Basket and detachable part", "Detachable part only",
                "Fit test - basket seat", "Fit test - detachable part", "Fit test - skimmer rim"];
DETACH_CHOICES = ["Base", "Rim"];

OFFSET_OF_CLIP_CYLINDER = Clip_height;

COUPON_LABEL_FONT = "Liberation Sans:style=Bold";

CUT_DELTA = 5;           // extra distance to cut to enable faster rendering
OVERCUT = 1;             // how far the seat and rim-bore cutters run past the faces they open
MIN_PITCH = 1.5;         // smallest hole pitch the loops accept; guards against division by zero

// the following are offsets for bottom holes such that there is holes run along the center of the base.
// if one prefers center to be filled, change the following to 0.
BOTTOM_HOLES_X_OFFSET = ((Base_hole_x_size + Base_hole_x_spacing) / 2);
BOTTOM_HOLES_Y_OFFSET = ((Base_hole_y_size + Base_hole_y_spacing) / 2);

TOP_RADIUS    = Top_diameter / 2;
BOTTOM_RADIUS = Bottom_diameter / 2;

MIN_HEIGHT_BOTTOM_HOLES = Base_thickness + Side_hole_row_spacing + Side_hole_height / 2;
MIN_HEIGHT_TOP_HOLES    = Rim_height + Side_hole_row_spacing + Side_hole_height / 2;

CUTOUT_RADIUS_ADJUSTMENT = (Side_thickness - (TOP_RADIUS - BOTTOM_RADIUS) * (Base_thickness / Basket_height));

BOTTOM_RIM_ADJUSTMENT = (TOP_RADIUS - BOTTOM_RADIUS) * (Rim_height / Basket_height);

TAN_IA = tan(Interface_angle);
SLOPE  = (TOP_RADIUS - BOTTOM_RADIUS) / Basket_height;   // radial change of the wall per mm of height

// Circles get just enough facets to stay within CIRCLE_TOLERANCE of a true circle at the largest radius in
// the model. Every circle shares one count, so a seat and its part keep matching facets.
CIRCLE_TOLERANCE = 0.02;
CIRCLE_R_MAX = max(TOP_RADIUS, BOTTOM_RADIUS) + Rim_width + Rim_height * TAN_IA;   // no circle is larger
CYLINDER_FACES = (Circle_facets > 0) ? Circle_facets : ceil(180 / acos(1 - CIRCLE_TOLERANCE / CIRCLE_R_MAX));
CLIP_CYLINDER_FACES = max(36, ceil(180 / acos(1 - CIRCLE_TOLERANCE / (2 * Clip_height))));

// detachable base: the seat runs from the basket's inner wall to its bottom face
SEAT_R_INNER = BOTTOM_RADIUS - CUTOUT_RADIUS_ADJUSTMENT;    // where the seat meets the inner wall
SEAT_R_OUTER = SEAT_R_INNER - Base_thickness * TAN_IA;      // at the basket's bottom face

// detachable rim: bore radius at the rim's lower face
RIM_BORE_R0 = TOP_RADIUS - BOTTOM_RIM_ADJUSTMENT + Fit_clearance;

// Gap between the nested part and the basket, checked at both faces of the part.
// The base nests in the rim end of the upside-down basket; the rim nests around the bottom of the upright basket.
BASE_GAP_AT_BED = (TOP_RADIUS - CUTOUT_RADIUS_ADJUSTMENT - Base_thickness * SLOPE) - (SEAT_R_INNER - Fit_clearance);
BASE_NEST_GAP   = min(BASE_GAP_AT_BED, BASE_GAP_AT_BED + Base_thickness * (TAN_IA - SLOPE));
RIM_GAP_AT_BED  = RIM_BORE_R0 - BOTTOM_RADIUS;
RIM_NEST_GAP    = min(RIM_GAP_AT_BED, RIM_GAP_AT_BED + Rim_height * (TAN_IA - SLOPE));
NEST_GAP        = (DETACH_BASE == 1) ? BASE_NEST_GAP : RIM_NEST_GAP;

PLACE_BESIDE  = Part_to_print == "Basket and detachable part" && NEST_GAP < Nested_part_min_gap;
BASKET_MAX_R  = (DETACH_BASE == 1) ? TOP_RADIUS + Rim_width
                                   : max(TOP_RADIUS, TOP_RADIUS - BOTTOM_RIM_ADJUSTMENT + Rim_height * TAN_IA);
PART_MAX_R    = (DETACH_BASE == 1) ? SEAT_R_INNER - Fit_clearance : TOP_RADIUS + Rim_width;
PART_OFFSET_X = PLACE_BESIDE ? BASKET_MAX_R + Nested_part_min_gap + PART_MAX_R : 0;

// holes stay Base_hole_edge_margin inside the base's narrow face, measured from the basket's inner wall
BASE_HOLE_MARGIN = Base_thickness * TAN_IA + Fit_clearance + Base_hole_edge_margin;

// fit-test coupons
COUPON_SLAB_R  = max(TOP_RADIUS, BOTTOM_RADIUS) + Rim_width + Rim_height * TAN_IA + 1;  // clears every basket radius
COUPON_LABEL_TEXT = str(Fit_clearance);
// detachable base coupon: a ring with the base's chamfer, cut to Coupon_ring_width at its narrow face
COUPON_RING_R_OUT = SEAT_R_OUTER - Fit_clearance;                      // narrow (top) face, outer edge
COUPON_RING_R_IN  = COUPON_RING_R_OUT - Coupon_ring_width;
// detachable rim coupon: the rim ring itself; its top face runs from the bore's top edge to the outer edge
RIM_BORE_R_TOP = RIM_BORE_R0 + Rim_height * TAN_IA;
COUPON_LABEL_R    = (DETACH_BASE == 1) ? (COUPON_RING_R_OUT + COUPON_RING_R_IN) / 2
                                       : (RIM_BORE_R_TOP + TOP_RADIUS + Rim_width) / 2;
COUPON_LABEL_BAND = (DETACH_BASE == 1) ? Coupon_ring_width : TOP_RADIUS + Rim_width - RIM_BORE_R_TOP;
COUPON_LABEL_SIZE = min(5, 0.6 * COUPON_LABEL_BAND);
COUPON_PART_TOP   = (DETACH_BASE == 1) ? Base_thickness : Rim_height;
SEAT_END_HEIGHT   = (DETACH_BASE == 1) ? Base_thickness : Rim_height;  // height of the seat (base) or flare (rim)

// Utility to clamp values without functions that return arrays
function clamp(x, lo, hi) = max(lo, min(hi, x));
function vsum(v, i = 0) = i >= len(v) ? 0 : v[i] + vsum(v, i + 1);

// Guarded rows calculation for tiny Z features
function rows_guarded() =
    max(0, floor((Basket_height - MIN_HEIGHT_BOTTOM_HOLES - MIN_HEIGHT_TOP_HOLES)
                 / max(Side_hole_height + Side_hole_row_spacing, MIN_PITCH)));

// Side holes in one row, both halves of the basket (used by the summary echo)
function side_holes_in_row(radius) =
    2 * clamp(floor(radius * PI / max(Side_hole_width + Side_hole_spacing, MIN_PITCH)), 1, 1000);

// ---- guards
// Each message names the parameter, its value and the limit it breaks.
assert(len([for (c = PART_CHOICES) if (c == Part_to_print) c]) == 1,
       str("Part_to_print is \"", Part_to_print, "\"; it must be one of: ", PART_CHOICES));
assert(len([for (c = DETACH_CHOICES) if (c == Detachable_part) c]) == 1,
       str("Detachable_part is \"", Detachable_part, "\"; it must be one of: ", DETACH_CHOICES));
assert(Nested_part_min_gap >= 0,
       str("Nested_part_min_gap is ", Nested_part_min_gap, " mm; it cannot be negative."));
assert(Bottom_diameter > 0,
       str("Bottom_diameter is ", Bottom_diameter, " mm; it must be more than 0 mm."));
assert(Top_diameter >= Bottom_diameter,
       str("Top_diameter is ", Top_diameter, " mm; it must be at least Bottom_diameter (", Bottom_diameter,
           " mm), or the detachable part cannot be fitted."));
assert(Basket_height >= Rim_height + Base_thickness + 1,
       str("Basket_height is ", Basket_height, " mm; it must be at least Rim_height plus Base_thickness plus 1 mm, ",
           "which is ", Rim_height + Base_thickness + 1, " mm."));
assert(Side_thickness > 0 && BOTTOM_RADIUS - CUTOUT_RADIUS_ADJUSTMENT > 0,
       str("Side_thickness is ", Side_thickness, " mm; it must be more than 0 mm and less than ",
           BOTTOM_RADIUS + SLOPE * Base_thickness, " mm, or the basket has no inside."));
assert(Base_thickness > 0,
       str("Base_thickness is ", Base_thickness, " mm; it must be more than 0 mm."));
assert(Rim_width > 0,
       str("Rim_width is ", Rim_width, " mm; it must be more than 0 mm."));
assert(Rim_height > 0,
       str("Rim_height is ", Rim_height, " mm; it must be more than 0 mm."));
assert(DETACH_BASE == 1 || RIM_BORE_R_TOP < TOP_RADIUS + Rim_width,
       str("Rim_width is ", Rim_width, " mm; the detachable rim's bore reaches its outer edge, so it must be more than ",
           RIM_BORE_R_TOP - TOP_RADIUS, " mm with this Rim_height, Interface_angle and Fit_clearance."));
assert(Side_hole_width > 0,
       str("Side_hole_width is ", Side_hole_width, " mm; it must be more than 0 mm."));
assert(Side_hole_height > 0,
       str("Side_hole_height is ", Side_hole_height, " mm; it must be more than 0 mm."));
assert(Side_hole_spacing > 0,
       str("Side_hole_spacing is ", Side_hole_spacing, " mm; it must be more than 0 mm, or the holes in a row merge."));
assert(Side_hole_row_spacing > 0,
       str("Side_hole_row_spacing is ", Side_hole_row_spacing, " mm; it must be more than 0 mm, or the rows merge."));
assert(Base_hole_x_size > 0 && Base_hole_y_size > 0,
       str("Base_hole_x_size and Base_hole_y_size are ", Base_hole_x_size, " and ", Base_hole_y_size,
           " mm; both must be more than 0 mm."));
assert(Base_hole_x_spacing > 0 && Base_hole_y_spacing > 0,
       str("Base_hole_x_spacing and Base_hole_y_spacing are ", Base_hole_x_spacing, " and ", Base_hole_y_spacing,
           " mm; both must be more than 0 mm, or the base holes merge."));
assert(Base_hole_edge_margin >= 0,
       str("Base_hole_edge_margin is ", Base_hole_edge_margin, " mm; it cannot be negative."));
assert(Fit_clearance >= 0 && Fit_clearance <= 2,
       str("Fit_clearance is ", Fit_clearance, " mm; it must be between 0 and 2 mm."));
assert(Interface_angle > 0 && Interface_angle < 90,
       str("Interface_angle is ", Interface_angle, " degrees; it must be between 0 and 90 degrees."));
assert(SEAT_R_OUTER - Fit_clearance - Base_hole_edge_margin > 0,
       str("The base's narrow face would be ", SEAT_R_OUTER - Fit_clearance, " mm in radius, which leaves no room for ",
           "Base_hole_edge_margin (", Base_hole_edge_margin, " mm). Reduce Interface_angle, Base_thickness, ",
           "Fit_clearance or Base_hole_edge_margin."));
assert(Coupon_seat_height >= SEAT_END_HEIGHT + 1 && Coupon_seat_height <= Basket_height,
       str("Coupon_seat_height is ", Coupon_seat_height, " mm; it must be between ", SEAT_END_HEIGHT + 1,
           " mm (the seat plus 1 mm of wall) and the basket height of ", Basket_height, " mm."));
assert(Coupon_rim_height >= Rim_height + 1 && Coupon_rim_height <= Basket_height,
       str("Coupon_rim_height is ", Coupon_rim_height, " mm; it must be between ", Rim_height + 1,
           " mm (the rim plus 1 mm of wall) and the basket height of ", Basket_height, " mm."));
assert(Coupon_ring_width > 0 && COUPON_RING_R_IN > 1,
       str("Coupon_ring_width is ", Coupon_ring_width, " mm; it must be more than 0 and less than ",
           COUPON_RING_R_OUT - 1, " mm."));
assert(Coupon_label_depth > 0 && Coupon_label_depth < COUPON_PART_TOP,
       str("Coupon_label_depth is ", Coupon_label_depth, " mm; it must be more than 0 mm and less than the part's ",
           "thickness of ", COUPON_PART_TOP, " mm."));
assert(Clip_pairs >= 0 && Clip_pairs == floor(Clip_pairs),
       str("Clip_pairs is ", Clip_pairs, "; it must be a whole number, 0 or more."));
assert(Clip_pairs == 0 || (Clip_height > 0 && Clip_width > 0),
       str("Clip_height and Clip_width are ", Clip_height, " and ", Clip_width, " mm; both must be more than 0 mm."));
assert((Circle_facets == 0 || Circle_facets >= 3) && Circle_facets == floor(Circle_facets),
       str("Circle_facets is ", Circle_facets, "; it must be 0 (automatic) or a whole number, 3 or more."));

// ---- summary
SIDE_ROWS = rows_guarded() + 1;
STEP_Z_SUMMARY = max(Side_hole_height + Side_hole_row_spacing, MIN_PITCH);
SIDE_HOLE_COUNT = vsum([for (i = [0 : SIDE_ROWS - 1])
    side_holes_in_row(BOTTOM_RADIUS + ((MIN_HEIGHT_BOTTOM_HOLES + i * STEP_Z_SUMMARY) / Basket_height) * (TOP_RADIUS - BOTTOM_RADIUS))]);
SIDE_OPEN_PERCENT = 100 * (Side_hole_width * Side_hole_height)
    / ((Side_hole_width + Side_hole_spacing) * (Side_hole_height + Side_hole_row_spacing));
echo(str("SUMMARY side holes: ", SIDE_ROWS, " rows, ", SIDE_HOLE_COUNT, " holes of ", Side_hole_width, " x ",
         Side_hole_height, " mm; about ", round(SIDE_OPEN_PERCENT), "% of the perforated band is open"));
if (DETACH_BASE == 1) {
    echo(str("SUMMARY base seat: radius ", SEAT_R_INNER, " -> ", SEAT_R_OUTER, " mm; base part ",
             SEAT_R_INNER - Fit_clearance, " -> ", SEAT_R_OUTER - Fit_clearance, " mm"));
} else {
    echo(str("SUMMARY rim bore: radius ", RIM_BORE_R0, " mm at its lower face; basket flare starts at ",
             TOP_RADIUS - BOTTOM_RIM_ADJUSTMENT, " mm"));
}
echo(str("SUMMARY circles: ", CYLINDER_FACES, " facets; largest gap to a true circle ",
         CIRCLE_R_MAX * (1 - cos(180 / CYLINDER_FACES)), " mm"));
echo(str("SUMMARY nesting gap: ", NEST_GAP, " mm (minimum ", Nested_part_min_gap, " mm)"));
echo(str("SUMMARY part: ", Part_to_print));
if (Part_to_print == "Fit test - detachable part")
    echo(str("SUMMARY coupon label: ", Coupon_label ? COUPON_LABEL_TEXT : "(off)",
             " (Fit_clearance ", Fit_clearance, " mm)"));
if (PLACE_BESIDE)
    echo(str("NOTE: the detachable ", DETACH_BASE == 1 ? "base" : "rim", " would sit only ", NEST_GAP,
             " mm from the basket, so it is placed beside it. The pair is wider than most beds: split them",
             " in the slicer, or export each part alone with Part_to_print."));

// One row of side holes at a height, on a wall of the given outer radius. The row's rectangles are united in
// 2D and extruded once, which OpenSCAD 2021.01 renders far faster than one cube per hole. Each rectangle is the
// footprint of the cube cutter that v1.4 used, so the holes are unchanged.
module generate_side_holes(height, radius) {
    // circumference for 180 degrees; holes for half the basket, mirrored by the +/- radius translates
    c_half = radius * PI;
    // prevent insane counts or divide by zero when holes are tiny or spacing is small
    pitch_xy = max(Side_hole_width + Side_hole_spacing, MIN_PITCH);
    number_of_holes = clamp(floor(c_half / pitch_xy), 1, 1000);   // hard cap to keep memory sane
    degree_per_hole = 180 / number_of_holes;

    // Cutters are exactly the hole size; only their radial length overshoots the wall
    cutter_x = Side_thickness * (1 + (TOP_RADIUS - BOTTOM_RADIUS) / Basket_height) + 2 * CUT_DELTA;

    translate([0, 0, height - Side_hole_height / 2])
        linear_extrude(height = Side_hole_height)
            for (i = [0 : (number_of_holes - 1)])
                rotate(i * degree_per_hole) {
                    translate([ radius - CUTOUT_RADIUS_ADJUSTMENT / 2, 0])
                        square([cutter_x, Side_hole_width], center = true);
                    translate([-radius + CUTOUT_RADIUS_ADJUSTMENT / 2, 0])
                        square([cutter_x, Side_hole_width], center = true);
                }
}

// Base holes: a grid of strips, kept spacing_from_edge inside the base's edge, drawn in 2D and extruded once
module generate_base_holes(spacing_from_edge) {
    translate([0, 0, -CUT_DELTA])
        linear_extrude(height = Base_thickness + 2 * CUT_DELTA) intersection() {
            translate([BOTTOM_HOLES_X_OFFSET, BOTTOM_HOLES_Y_OFFSET]) intersection() {
                union() {
                    for (x = [((Base_hole_x_size + Base_hole_x_spacing) / 2)
                              : (Base_hole_x_spacing + Base_hole_x_size)
                              : BOTTOM_RADIUS + BOTTOM_HOLES_X_OFFSET]) {
                        translate([ x, 0]) square([Base_hole_x_size, 2 * BOTTOM_RADIUS], center = true);
                        translate([-x, 0]) square([Base_hole_x_size, 2 * BOTTOM_RADIUS], center = true);
                    }
                }
                union() {
                    for (y = [((Base_hole_y_size + Base_hole_y_spacing) / 2)
                              : (Base_hole_y_spacing + Base_hole_y_size)
                              : BOTTOM_RADIUS + BOTTOM_HOLES_Y_OFFSET]) {
                        translate([0,  y]) square([2 * BOTTOM_RADIUS, Base_hole_y_size], center = true);
                        translate([0, -y]) square([2 * BOTTOM_RADIUS, Base_hole_y_size], center = true);
                    }
                }
            }
            circle(r = max(0.1, BOTTOM_RADIUS - CUTOUT_RADIUS_ADJUSTMENT - spacing_from_edge), $fn = CYLINDER_FACES);
        }
}

module generate_clips(radius) {
    degree_per_hole = 180 / Clip_pairs;
    union() {
        for (i = [0:(Clip_pairs - 1)]) {
            rotate(a = (i * degree_per_hole), v = [0, 0, 1])
            rotate(a = 90, v = [1, 0, 0]) union() {
                translate ([ radius + (2 * DETACH_BASE - 1) * OFFSET_OF_CLIP_CYLINDER, 0, 0])
                    cylinder(h = Clip_width, r = (Clip_height + OFFSET_OF_CLIP_CYLINDER), center = true, $fn = CLIP_CYLINDER_FACES);
                translate ([-radius - (2 * DETACH_BASE - 1) * OFFSET_OF_CLIP_CYLINDER, 0, 0])
                    cylinder(h = Clip_width, r = (Clip_height + OFFSET_OF_CLIP_CYLINDER), center = true, $fn = CLIP_CYLINDER_FACES);
            }
        }
    }
}

module generate_clips_isolated(height, radius) {
    if (DETACH_BASE == 1) {
        translate ([0, 0, height]) intersection() {
            generate_clips(radius);
            isolation_height = 2 * (Clip_height + OFFSET_OF_CLIP_CYLINDER) *
                               sin(acos(OFFSET_OF_CLIP_CYLINDER/(Clip_height + OFFSET_OF_CLIP_CYLINDER)));
            cylinder(h = isolation_height,
                     r1 = (radius + Clip_overlap + (2 * DETACH_BASE - 1) * (isolation_height / 2) * (TOP_RADIUS - BOTTOM_RADIUS) / Basket_height),
                     r2 = (radius + Clip_overlap - (2 * DETACH_BASE - 1) * (isolation_height / 2) * (TOP_RADIUS - BOTTOM_RADIUS) / Basket_height),
                     center = true, $fn = CYLINDER_FACES);
        }
    } else {
        translate ([0, 0, height]) difference() {
            generate_clips(radius);
            isolation_height = 2 * (Clip_height + OFFSET_OF_CLIP_CYLINDER);
            cylinder(h = isolation_height,
                     r1 = (radius + Clip_overlap + (2 * DETACH_BASE - 1) * (isolation_height / 2) * (TOP_RADIUS - BOTTOM_RADIUS) / Basket_height),
                     r2 = (radius + Clip_overlap - (2 * DETACH_BASE - 1) * (isolation_height / 2) * (TOP_RADIUS - BOTTOM_RADIUS) / Basket_height),
                     center = true, $fn = CYLINDER_FACES);
        }
    }
}
// ---- geometry modules
// Each module builds one piece of v1.4's geometry. Before the v1.5 render speed-up they used v1.4's primitives
// in the same order and matched it exactly; the v1.5 render speed-up changed the facet count and the cutter
// construction, so they now match v1.4 within 0.5% by volume, with the same holes.

// The basket's outer body before any cutting
module basket_solid() {
    if (DETACH_BASE == 0) {
        union () {
            cylinder(h = Basket_height, r1 = BOTTOM_RADIUS, r2 = TOP_RADIUS, $fn = CYLINDER_FACES);
            translate([0, 0, Basket_height - Rim_height])
                cylinder(h = Rim_height, r1 = TOP_RADIUS - BOTTOM_RIM_ADJUSTMENT,
                         r2 = TOP_RADIUS - BOTTOM_RIM_ADJUSTMENT + (Rim_height * TAN_IA), $fn = CYLINDER_FACES);
        }
    } else {
        union () {
            cylinder(h = Basket_height, r2 = BOTTOM_RADIUS, r1 = TOP_RADIUS, $fn = CYLINDER_FACES);
            cylinder(h = Rim_height, r = TOP_RADIUS + Rim_width, $fn = CYLINDER_FACES);
        }
    }
}

// The basket's hollow interior
module inner_cutter() {
    if (DETACH_BASE == 0)
        translate([0, 0, Base_thickness])
            cylinder (h = Basket_height, r1 = BOTTOM_RADIUS - CUTOUT_RADIUS_ADJUSTMENT,
                      r2 = TOP_RADIUS - CUTOUT_RADIUS_ADJUSTMENT, $fn = CYLINDER_FACES);
    else
        translate([0, 0, -Base_thickness])
            cylinder (h = Basket_height, r2 = BOTTOM_RADIUS - CUTOUT_RADIUS_ADJUSTMENT,
                      r1 = TOP_RADIUS - CUTOUT_RADIUS_ADJUSTMENT, $fn = CYLINDER_FACES);
}

// Base seat (detachable base only): same angle as the base's chamfer, running OVERCUT past the bottom face
module seat_cutter() {
    translate ([0, 0, Basket_height - Base_thickness])
        cylinder(h = Base_thickness + OVERCUT, r1 = SEAT_R_INNER,
                 r2 = SEAT_R_INNER - (Base_thickness + OVERCUT) * TAN_IA, $fn = CYLINDER_FACES);
}

// Side-hole cutters. Given a z range, only the rows lying wholly inside it, with 0.5 mm to spare, are made,
// so a coupon's cut face never grazes a hole.
module side_hole_cutters(zmin = -1e9, zmax = 1e9) {
    number_of_rows = rows_guarded();
    step_z = max(Side_hole_height + Side_hole_row_spacing, MIN_PITCH);
    for (row = [0 : step_z : (number_of_rows * step_z)]) {
        h = (DETACH_BASE == 0) ? MIN_HEIGHT_BOTTOM_HOLES + row + 0.001                  // nudge to avoid exact tangency
                               : Basket_height - MIN_HEIGHT_BOTTOM_HOLES - row - 0.001;
        r = (DETACH_BASE == 0) ? BOTTOM_RADIUS + (h / Basket_height) * (TOP_RADIUS - BOTTOM_RADIUS)
                               : TOP_RADIUS - (h / Basket_height) * (TOP_RADIUS - BOTTOM_RADIUS);
        if (h - Side_hole_height / 2 >= zmin + 0.5 && h + Side_hole_height / 2 <= zmax - 0.5)
            generate_side_holes(h, r);
    }
}

// The finished basket
module basket() {
    // The simple cutters come off one at a time; only the hole cutters are united first. Uniting the inner
    // cavity with the hole cutters would make CGAL intersect every hole with the inner wall twice.
    difference() {
        basket_solid();
        inner_cutter();
        if (DETACH_BASE == 1) seat_cutter();
        // precompiled hole cutters keep the preview's CSG tree small
        render() union() {
            side_hole_cutters();
            if (DETACH_BASE == 0) generate_base_holes(Base_hole_edge_margin);   // floor holes
        }
    }
    if (Clip_pairs > 0) {
        if (DETACH_BASE == 0) {
            clip_height = Basket_height - Rim_height - Clip_distance_from_interface;
            generate_clips_isolated(clip_height, (BOTTOM_RADIUS + (clip_height / Basket_height) * (TOP_RADIUS - BOTTOM_RADIUS)));
        } else {
            clip_height = Basket_height - Base_thickness - Clip_distance_from_interface;
            generate_clips_isolated(clip_height, (TOP_RADIUS - Side_thickness - (clip_height / Basket_height) * (TOP_RADIUS - BOTTOM_RADIUS)));
        }
    }
}

// Detachable rim's bore: Fit_clearance wider than the basket's flare, overrunning both faces
module rim_bore_cutter() {
    translate ([0, 0, -OVERCUT])
        cylinder(h = Rim_height + 2 * OVERCUT, r1 = RIM_BORE_R0 - OVERCUT * TAN_IA,
                 r2 = RIM_BORE_R0 + (Rim_height + OVERCUT) * TAN_IA, $fn = CYLINDER_FACES);
}

// Detachable base's outline: Fit_clearance smaller than its seat
module base_outline() {
    cylinder(h = Base_thickness, r1 = SEAT_R_INNER - Fit_clearance,
             r2 = SEAT_R_OUTER - Fit_clearance, $fn = CYLINDER_FACES);
}

// The detachable part: the base (DETACH_BASE = 1) or the rim (DETACH_BASE = 0)
module detachable_part() {
    if (DETACH_BASE == 0) {
        difference() {
            cylinder(h = Rim_height, r = TOP_RADIUS + Rim_width, $fn = CYLINDER_FACES);
            rim_bore_cutter();
        }
    } else {
        difference() {
            base_outline();
            // pre-render base hole cutters as well for consistency
            render() generate_base_holes(BASE_HOLE_MARGIN);
        }
    }
}

// ---- fit-test coupons

// Slab that keeps the basket between z0 and z1
module coupon_slab(z0, z1) {
    translate([0, 0, z0]) cylinder(h = z1 - z0, r = COUPON_SLAB_R, $fn = 64);
}

// Fit test - basket seat: a band at the end where the detachable part fits, in the basket's print orientation.
// In both modes that end is the top: the base seat of the upside-down basket, or the flare of the upright one.
// Side holes are left out; they do not affect the fit.
module coupon_basket_seat() {
    z0 = Basket_height - Coupon_seat_height;
    translate([0, 0, -z0]) intersection() {
        difference() {
            basket_solid();
            render() union() {
                inner_cutter();
                if (DETACH_BASE == 1) seat_cutter();
            }
        }
        coupon_slab(z0, Basket_height + 1);
    }
}

// Fit test - detachable part, with Fit_clearance engraved on its top face.
// Base: a ring with the base's own chamfer, Coupon_ring_width wide at its narrow face. Rim: the rim ring itself.
module coupon_detachable_part() {
    difference() {
        if (DETACH_BASE == 1) {
            difference() {
                base_outline();
                translate([0, 0, -1]) cylinder(h = Base_thickness + 2, r = COUPON_RING_R_IN, $fn = CYLINDER_FACES);
            }
        } else {
            difference() {
                cylinder(h = Rim_height, r = TOP_RADIUS + Rim_width, $fn = CYLINDER_FACES);
                rim_bore_cutter();
            }
        }
        if (Coupon_label)
            translate([0, -COUPON_LABEL_R, COUPON_PART_TOP - Coupon_label_depth])
                linear_extrude(height = Coupon_label_depth + 1)
                    text(COUPON_LABEL_TEXT, size = COUPON_LABEL_SIZE, font = COUPON_LABEL_FONT,
                         halign = "center", valign = "center");
    }
}

// Fit test - skimmer rim: a band at the rim end, in the basket's print orientation, with the side-hole rows
// that lie wholly inside it. The rim end is the bottom of the upside-down basket (detachable base) or the
// top of the upright basket, where the detachable rim sits (detachable rim).
module coupon_skimmer_rim() {
    if (DETACH_BASE == 1) {
        intersection() {
            difference() {
                basket_solid();
                render() union() {
                    inner_cutter();
                    side_hole_cutters(0, Coupon_rim_height);
                }
            }
            coupon_slab(-1, Coupon_rim_height);
        }
    } else {
        z0 = Basket_height - Coupon_rim_height;
        translate([0, 0, -z0]) intersection() {
            difference() {
                basket_solid();
                render() union() {
                    inner_cutter();
                    side_hole_cutters(z0, Basket_height);
                }
            }
            coupon_slab(z0, Basket_height + 1);
        }
    }
}

// ---- what to export
if (Part_to_print == "Basket only") {
    basket();
} else if (Part_to_print == "Basket and detachable part") {
    // same order as v1.4: the rim before the basket, the base after it
    if (DETACH_BASE == 0) {
        translate([PART_OFFSET_X, 0, 0]) detachable_part();
        basket();
    } else {
        basket();
        translate([PART_OFFSET_X, 0, 0]) detachable_part();
    }
} else if (Part_to_print == "Detachable part only") {
    detachable_part();
} else if (Part_to_print == "Fit test - basket seat") {
    coupon_basket_seat();
} else if (Part_to_print == "Fit test - detachable part") {
    coupon_detachable_part();
} else if (Part_to_print == "Fit test - skimmer rim") {
    coupon_skimmer_rim();
}
