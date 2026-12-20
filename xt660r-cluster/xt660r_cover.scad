// XT660R instrument cluster: replacement top cover
//
// The cover is rebuilt from 3D scans of the cluster cover. The top surface is made only of the flat
// panels measured from the scan (meshes/roof_*.stl: every flat area exactly planar); the walls come
// from a straight-line outline with the moulding draft (cover_geometry.scad). Everything that has to
// fit is an adjustable feature here: rim groove, screw posts, rubber button holes, the slot between
// the arm and the body, and window A (the indicator lens) with its lens pocket.
//
// Render with part = "test_slice" first: the arm and button area with two screw posts,
// to check the fit on the cluster's bottom half before printing the whole cover.
//
// Units: mm. Frame, seen from the front: the indicator arm points to -X (left), Z up, table at Z = 0.
// A recent OpenSCAD (2024 or newer, Manifold backend) renders this in seconds.

include <cover_data.scad>
include <cover_geometry.scad>

/* [What to make] */
// test_slice: arm + buttons + 2 posts.  full: whole cover.  lens_a: 2D outline of the indicator acrylic (export as DXF/SVG).
part = "test_slice"; // [test_slice, full, lens_a]
// The test slice keeps the arm side: everything left of X = -slice_x.
slice_x = 25;

/* [Rim] */
// Height of the rim face (the edge that sits on the bottom half). The meshes were built with 2.9.
rim_z = 2.9;
// Rim profile, measured in from the outside edge (the walls are 3.5 mm thick):
//   outer lip (full height) | groove | inner lip (shorter) | inside
// Width of the outer lip.
rim_outer_lip = 1.4;
// Width of the groove between the two lips.
rim_groove_w = 1.4;
// How far the groove goes up into the wall, from the rim face.
rim_groove_depth = 3.6;
// How far the inner lip sits back (up) from the rim face.
rim_inner_lip_setback = 2.1;
// The groove and inner lip only exist on the main body, right of this X. Along the arm, the curve
// and the left of the body the scan shows no inner lip: inside the outer lip the wall slopes away at 45 degrees.
rim_inner_lip_from_x = 5;
// Where that 45 degree slope starts, measured in from the outside edge.
rim_chamfer_start = 1.6;

/* [Screw posts] */
// Thickness of the rib that ties a post to the nearest wall.
post_rib_t = 1.2;
// Screw hole diameter. 2.5 suits an M3 self-tapping screw in PETG. Use 2.2 for M2.6.
post_hole_d = 2.5;
// How deep the screw hole goes into the post.
post_hole_depth = 10;

/* [Rubber buttons] */
// Room between the rubber button and the hole, per side.
button_clearance = 0.25;
// Ridge inside each hole that the rubber clips onto: how far it sticks in, per side.
button_ridge_w = 1.0;
// Thickness of the ridge. The ridge is flat; its top is level with the lowest point of the hole's
// edge (the low side of the sloped face), measured per button in cover_data.scad.
button_ridge_t = 2.0;
// Move the ridge up (+) or down (-) from that height.
button_ridge_offset = 0;
// Wall of the guide ring around each button on the inside.
button_ring_wall = 1.6;
// Bottom of the guide ring (Z). Test print: 16.5 was 1-1.5 mm too deep.
button_ring_bottom_z = 17.75;

/* [Slot between the arm and the body] */
// Width of the slot.
joint_gap_w = 1.2;
// Depth of the slot, down from the arm's top face.
joint_gap_depth = 4.0;
// Wall around the slot on the inside (keeps it closed from the inside).
joint_rib_wall = 1.2;
// 45 degree chamfer on both top edges of the slot (0 = sharp).
slot_edge_chamfer = 0.5;

/* [Window A: indicator lens] */
// Even border between the window and the edges of the arm's flat top.
window_border = 2.8;
// Acrylic thickness.
lens_t = 2.0;
// How far the acrylic reaches past the opening on every side (rests on the ledge).
lens_ledge = 1.5;
// Gap between the acrylic and the pocket wall, per side.
lens_clearance = 0.15;
// Plastic between the cover face and the acrylic.
front_wall = 1.6;
// Wall around the acrylic pocket on the inside.
pocket_wall = 1.6;
// How far the pocket wall reaches below the back of the acrylic (glue / retention).
pocket_lip = 0.6;

$fn = 64;

// ---------------------------------------------------------------- cover body
// Built by tools/geom.py: walls from the straight-line outline (with draft) capped by the top
// surface made of the scanned flat panels, and the same moved in by the wall thickness for the inside.
module body_mesh()  { if (part == "test_slice") import("meshes/cover_body_slice.stl");  else import("meshes/cover_body.stl"); }
module outer_mesh() { if (part == "test_slice") import("meshes/cover_outer_slice.stl"); else import("meshes/cover_outer.stl"); }

// ---------------------------------------------------------------- helpers
module in_window_frame() { multmatrix(win_a_frame) children(); }
// Window A: the arm's flat top shrunk by an even border, so every window edge follows an arm edge.
module win_a_2d(grow = 0) { offset(delta = grow - window_border) polygon(arm_top_poly); }
// A prism of the window outline grown by `grow`, from w0 to w1 along the face normal.
module win_a_prism(grow, w0, w1) {
    in_window_frame() translate([0, 0, w0]) linear_extrude(w1 - w0) win_a_2d(grow);
}
// Oval with adjustable squareness: n = 2 is an ellipse, higher n is closer to a rounded rectangle.
module oval_2d(len, wid, n = 2) {
    polygon([for (i = [0 : $fn - 1]) let (t = 360 * i / $fn)
        [len / 2 * sign(cos(t)) * pow(abs(cos(t)), 2 / n), wid / 2 * sign(sin(t)) * pow(abs(sin(t)), 2 / n)]]);
}
module button_place(b) { translate([b[0], b[1], 0]) rotate(b[4]) children(); }

// ---------------------------------------------------------------- window A
pocket_grow = lens_ledge + lens_clearance;
pocket_bottom_w = -(front_wall + lens_t + pocket_lip);

// Material added around the window: a solid block that gives the acrylic a flat seat,
// kept inside the cover's outer shape.
module window_a_add() {
    intersection() {
        win_a_prism(pocket_grow + pocket_wall, pocket_bottom_w, 0);
        outer_mesh();
    }
}
module window_a_cut() {
    // pocket for the acrylic, open toward the inside
    win_a_prism(pocket_grow, pocket_bottom_w - 1, -front_wall);
    // opening through the front wall: straight sides, no bevel
    win_a_prism(0, -front_wall - 0.01, 3);
}

// ---------------------------------------------------------------- slot between arm and body
module joint_slab(w, z0, z1) {
    translate([joint_point[0], joint_point[1], z0]) rotate(atan2(joint_dir[1], joint_dir[0]))
        translate([-150, -w / 2, 0]) cube([300, w, z1 - z0]);
}
slot_bottom = joint_arm_top_z - joint_gap_depth;
module joint_rib() {
    intersection() { joint_slab(joint_gap_w + 2 * joint_rib_wall, slot_bottom - joint_rib_wall, 40); outer_mesh(); }
}
module joint_slot() {
    joint_slab(joint_gap_w, slot_bottom, 40);
    // soften both lips: each side is chamfered from its own surface height
    if (slot_edge_chamfer > 0)
        for (side = [[joint_arm_side, joint_arm_top_z], [-joint_arm_side, joint_body_top_z]]) {
            s = side[0]; zt = side[1]; c = slot_edge_chamfer; h = joint_gap_w / 2;
            translate([joint_point[0], joint_point[1], 0]) rotate(atan2(joint_dir[1], joint_dir[0]))
                rotate([90, 0, 90]) linear_extrude(300, center = true)
                    polygon([[s * h, zt - c], [s * (h + c + 3), zt + 3], [s * h, zt + 3]]);
        }
}

// ---------------------------------------------------------------- screw posts
function post_tip(p) = p[4] ? rim_z + rim_inner_lip_setback : p[3];
module post_add(p) {
    tip = post_tip(p);
    intersection() {
        translate([p[0], p[1], tip]) cylinder(d = p[2], h = 40);
        // the part below the rim overlaps 1 mm into the body so the two always join
        union() { outer_mesh(); translate([p[0], p[1], tip]) cylinder(d = p[2] + 1, h = max(0, rim_z - tip) + 1); }
    }
    // rib from the post to the nearest inside wall (kept above the rim's inner lip)
    if (!is_undef(p[5])) intersection() {
        dx = p[5] - p[0]; dy = p[6] - p[1]; len = sqrt(dx * dx + dy * dy);
        rib_bottom = rim_z + rim_inner_lip_setback;
        translate([p[0], p[1], rib_bottom]) rotate(atan2(dy, dx))
            translate([0, -post_rib_t / 2, 0]) cube([len + 1.5, post_rib_t, 40]);
        outer_mesh();
    }
}
module post_cut(p) { translate([p[0], p[1], post_tip(p) - 1]) cylinder(d = post_hole_d, h = post_hole_depth + 1); }

// ---------------------------------------------------------------- buttons
// b = [x, y, rubber length, rubber width, angle, ridge top z, squareness]
module button_hole(b) {
    button_place(b) translate([0, 0, -1]) linear_extrude(45) oval_2d(b[2] + 2 * button_clearance, b[3] + 2 * button_clearance, b[6]);
}
// The ridge the rubber clips onto: a flat ring inside the hole, held by the guide ring wall around it.
module button_ridge(b) {
    L = b[2] + 2 * button_clearance; W = b[3] + 2 * button_clearance;
    top = b[5] + button_ridge_offset;
    intersection() {
        button_place(b) translate([0, 0, top - button_ridge_t]) linear_extrude(button_ridge_t)
            difference() { oval_2d(L + 0.4, W + 0.4, b[6]); oval_2d(L - 2 * button_ridge_w, W - 2 * button_ridge_w, b[6]); }
        outer_mesh();
    }
}
module button_ring(b) {
    L = b[2] + 2 * (button_clearance + button_ring_wall); W = b[3] + 2 * (button_clearance + button_ring_wall);
    intersection() {
        button_place(b) translate([0, 0, button_ring_bottom_z]) linear_extrude(30) oval_2d(L, W, b[6]);
        outer_mesh();
    }
}

// ---------------------------------------------------------------- rim (groove and inner lip)
module outline_2d(inset) { offset(delta = -inset) polygon(cover_outline); }
module rim_groove() {
    translate([0, 0, rim_z - 1]) linear_extrude(rim_groove_depth + 1)
        difference() { outline_2d(rim_outer_lip); outline_2d(rim_outer_lip + rim_groove_w); }
}
module lip_zone()    { translate([rim_inner_lip_from_x, -300, -50]) cube([600, 600, 100]); }
module chamfer_zone() { translate([rim_inner_lip_from_x - 600, -300, -50]) cube([600, 600, 100]); }
// 45 degree slope inside the outer lip, built from thin layers (0.25 mm, hidden inside the rim)
module rim_chamfer() {
    st = 0.25; n = ceil((1 + wall_t - rim_chamfer_start) / st);
    for (i = [0 : n - 1]) {
        z0 = rim_z - 1 + i * st;
        // only the wall band: posts standing inside the cover are left alone
        translate([0, 0, z0]) linear_extrude(st + 0.01)
            difference() { outline_2d(rim_chamfer_start + max(0, z0 + st - rim_z)); outline_2d(wall_t + 0.3); }
    }
}
wall_t = 3.5;   // side wall thickness the body was built with
module rim_cut() {
    intersection() {
        union() {
            // groove between the outer and inner lip
            rim_groove();
            // inner lip sits back from the rim face
            translate([0, 0, rim_z - 1]) linear_extrude(rim_inner_lip_setback + 1)
                outline_2d(rim_outer_lip + rim_groove_w);
        }
        lip_zone();
    }
    intersection() { rim_chamfer(); chamfer_zone(); }
}

// ---------------------------------------------------------------- assembly

module cover() {
    union() {
    difference() {
        union() {
            difference() { body_mesh(); rim_cut(); }   // posts are added after, so the rim cut leaves them whole
            window_a_add();
            joint_rib();
            button_ring(button_upper);
            button_ring(button_lower);
            post_add(post_logo_side);
            post_add(post_arm_tip);
            if (part != "test_slice") { post_add(post_lcd_top); post_add(post_lcd_bottom); }
        }
        window_a_cut();
        joint_slot();
        intersection() { rim_groove(); lip_zone(); }    // keeps posts and ribs out of the groove
        intersection() { rim_chamfer(); chamfer_zone(); }
        button_hole(button_upper);
        button_hole(button_lower);
        post_cut(post_logo_side);
        post_cut(post_arm_tip);
        if (part != "test_slice") { post_cut(post_lcd_top); post_cut(post_lcd_bottom); }
    }
    // ridges go in after the holes are cut
    button_ridge(button_upper);
    button_ridge(button_lower);
    }
}

if (part == "lens_a") {
    // Indicator acrylic outline, flat, for laser cutting (export as DXF or SVG).
    win_a_2d(lens_ledge);
} else if (part == "test_slice") {
    intersection() {
        cover();
        translate([-slice_x - 120, -70, -10]) cube([120, 140, 50]);
    }
} else {
    cover();
}
