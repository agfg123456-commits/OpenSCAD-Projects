// =====================================================================
//  Rissol mold - print in place, swings open, seals AND trims the edge
//  All units mm. Prints lying open and flat, no supports.
//
//  Closing it does two things around the edge:
//    1. a narrow band (seal_w) presses the two layers of dough together
//    2. a raised edge right outside that band pinches off the extra dough
//  The hinge side is the fold, so it has no seam.
//
//  Coordinates (as printed): Z up, hinge axis along X at y = 0, z = zh.
//  Half A (cutting edge) is on +Y, half B (flat land) on -Y.
// =====================================================================

/* [Shape] */
shape        = "round";   // [round, square]
round_d      = 90;        // round: finished half-moon is round_d x round_d/2
square_w     = 60;        // square: finished width along the hinge
square_l     = 60;        // square: finished length, fold to far edge
corner_r     = 6;         // square: corner radius

/* [Dough edge] */
seal_w       = 3;         // width of the flat sealed edge. Smaller = less dough
seal_gap     = 1.5;       // thickness of the sealed edge (both layers together)
edge_t       = 0.5;       // width of the cutting edge tip (about 1 nozzle line)

/* [Body] */
half_h       = 14;        // depth of each half (bed to seal face)
land_extra   = 0.8;       // B's land reaches this far past the edge, for hinge play
low_h        = 10;        // handles and hinge arms; lower, so scraps have room
handle_w     = 34;
handle_l     = 16;

/* [Hinge] */
hinge_clear  = 0.3;       // gap between hinge cones. Fused? try 0.4
hinge_preload= 0.3;       // takes up hinge play so the edge cuts near the fold
knuckle_r    = 5;
knuckle_a    = 5;         // width of the two outer knuckles
knuckle_b    = 8;         // width of the middle knuckle

/* [Dough cutter] */
// The cutter makes the flat, OPEN dough shape. It is bigger than the open
// mold because the dough has to curve over the filling and still reach past
// the trimming edge. The mold trims whatever is left over.
fill_bulge   = 10;        // how far the filling domes out on each side of the seal
trim_extra   = 3.5;       // dough left past the trimming edge once filled
side_extra   = 8;         // square only: extra at each hinge end (keeps off the hinge)
cut_h        = 15;        // cutter height
cut_wall     = 1.6;       // wall thickness, tapering to edge_t at the cutting edge
grip_w       = 6;         // rim you press on
grip_h       = 3;

/* [Output] */
part         = "both";    // [both, a, b, hinge_test, cutter]
close_angle  = 0;         // 0 = open as printed, 180 = closed (preview only)

/* [Hidden] */
$fn    = 96;
eps    = 0.01;
y0     = 0.5;                                   // each half stops this far from the axis
zh     = half_h + seal_gap/2 - hinge_preload/2; // hinge axis height
face   = 0.4;                                   // side gap between knuckles
rad    = hinge_clear * sqrt(2);                 // radial gap on a 45 deg cone
cone_r = 3.3;
cone_h = 2.7;
half_w = shape == "round" ? round_d/2 : square_w/2;
len_y  = shape == "round" ? round_d/2 : square_l;
kx     = half_w + 4;                            // first knuckle starts here
kx_b   = kx + knuckle_a + face;
kx_a2  = kx_b + knuckle_b + face;
kx_end = kx_a2 + knuckle_a;
arm_y0 = knuckle_r + 1;
arm_y1 = 15;

assert(shape == "round" || shape == "square", "shape must be round or square");
assert(knuckle_b > 2*(cone_h + rad) + 1, "middle knuckle too thin for its sockets");
assert(low_h < half_h - 2, "handles would trap the scrap dough");

// ---------- outline of the finished rissol, grown by o (always convex) ----
module outline(o) {
    offset(delta = o)
        if (shape == "round") circle(d = round_d, $fn = 180);
        else hull() for (s = [-1, 1]) {
            translate([s*(square_w/2 - corner_r), square_l - corner_r]) circle(corner_r);
            translate([s*(square_w/2 - 1) - 1, -10]) square([2, 1]);
        }
}
module front() translate([-200, y0]) square([400, 200]);

module wall_solid(o, h) linear_extrude(h) intersection() { outline(o); front(); }

module pocket() {
    translate([0, 0, -1]) linear_extrude(half_h + 10) outline(-seal_w);
    hull() {                       // soften the inner lip so dough does not tear
        translate([0, 0, half_h - 1]) linear_extrude(eps) outline(-seal_w);
        translate([0, 0, half_h + eps]) linear_extrude(eps) outline(-seal_w + 0.6);
    }
}

module handle() {
    linear_extrude(low_h) hull() {
        translate([-handle_w/2, len_y - 10]) square([handle_w, 1]);
        for (s = [-1, 1])
            translate([s*(handle_w/2 - 5), len_y + handle_l - 5]) circle(5);
    }
}

// ---------- hinge --------------------------------------------------------
// The underside is a 45 deg slope: prints without support, and never swings
// below the table when the mold is closed.
module knuckle(x, w) {
    c = knuckle_r * sqrt(2);
    translate([x, 0, 0]) rotate([90, 0, 90]) linear_extrude(w) {
        translate([0, zh]) circle(knuckle_r);
        hull() {
            translate([0, zh]) circle(knuckle_r);
            translate([zh - c, 0]) square([arm_y1 - (zh - c), low_h]);
        }
    }
}
module cone(x, dir, grow = 0)      // 45 deg, base on x, pointing along dir
    translate([x - dir*1, 0, zh]) rotate([0, dir*90, 0])
        cylinder(r1 = cone_r + 1 + grow, r2 = cone_r - cone_h, h = cone_h + 1 + grow);  // grow = deeper too

module hinge_a() {
    knuckle(kx, knuckle_a);
    knuckle(kx_a2, knuckle_a);
    intersection() {
        union() { cone(kx + knuckle_a, 1); cone(kx_a2, -1); }
        translate([kx + 1, -20, 0]) cube([kx_end - kx - 2, 40, 60]);
    }
}
module hinge_b() difference() {
    knuckle(kx_b, knuckle_b);
    cone(kx + knuckle_a, 1, rad);
    cone(kx_a2, -1, rad);
}

// ---------- one half, always modelled on +Y ------------------------------
module half(is_a) {
    difference() {
        union() {
            wall_solid(is_a ? edge_t : edge_t + land_extra, half_h);
            handle();
            for (m = [0, 1]) mirror([m, 0, 0]) translate([half_w - 12, arm_y0, 0])
                cube([kx_end - half_w + 12, arm_y1 - arm_y0, low_h]);
        }
        pocket();
    }
    // low tie bar beside the fold, well under the dough
    translate([-half_w + 1, y0 + 0.5, 0]) cube([2*half_w - 2, 5, 3]);

    if (is_a) difference() {       // cutting edge
        translate([0, 0, half_h - eps]) wall_solid(edge_t, seal_gap + eps);
        hull() {
            translate([0, 0, half_h - 2*eps]) linear_extrude(eps) outline(-0.7);
            translate([0, 0, half_h + seal_gap]) linear_extrude(eps) outline(0);
        }
    }
    for (m = [0, 1]) mirror([m, 0, 0]) if (is_a) hinge_a(); else hinge_b();
}

module half_a() half(true);
module half_b()
    translate([0, 0, zh]) rotate([-close_angle, 0, 0]) translate([0, 0, -zh])
        mirror([0, 1, 0]) half(false);

module both() { color("Goldenrod") half_a(); color("SteelBlue") half_b(); }

// ---------- dough cutter -------------------------------------------------
// Extra dough past the mold, per fold-to-edge side: the length a shallow arc
// gains over its flat width (8/3 * rise^2 / width), plus the trim allowance.
end_extra = ceil(8/3 * fill_bulge*fill_bulge / len_y + trim_extra);
dough_w   = shape == "round" ? round_d + 2*end_extra : square_w + 2*side_extra;
dough_l   = shape == "round" ? dough_w : 2*(square_l + end_extra);

module dough(o = 0) offset(delta = o)
    if (shape == "round") circle(d = dough_w, $fn = 180);
    else offset(r = corner_r + side_extra)
        square([dough_w, dough_l] - 2*(corner_r + side_extra)*[1, 1], center = true);

// Printed rim down, cutting edge up. The inside is straight, so the dough
// comes out exactly dough_w x dough_l; the taper is on the outside.
module cutter() {
    echo(str("CUTTER: dough ", dough_w, " x ", dough_l));
    difference() {
        union() {
            linear_extrude(grip_h) dough(grip_w);
            linear_extrude(cut_h - 5) dough(cut_wall);
            hull() {
                translate([0, 0, cut_h - 5 - eps]) linear_extrude(eps) dough(cut_wall);
                translate([0, 0, cut_h - eps]) linear_extrude(eps) dough(edge_t);
            }
        }
        translate([0, 0, -1]) linear_extrude(cut_h + 2) dough();
    }
    // cross bar: keeps the walls from flexing, and shows where the fold goes
    translate([-dough_w/2 - 1, -5, 0]) cube([dough_w + 2, 10, grip_h]);
}

if (part == "cutter") cutter();
else if (part == "a") half_a();
else if (part == "b") half_b();
else if (part == "hinge_test")
    // one hinge on its own, to check it frees up before the full print
    intersection() {
        both();
        translate([kx - 1.5, -50, -1]) cube([100, 100, 100]);
    }
else both();
