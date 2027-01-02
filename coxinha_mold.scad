// =====================================================================
//  Coxinha mold - teardrop, print in place, swings open, trims the dough
//  Two half-teardrop cups on a side hinge. Units mm. Prints open, no supports.
//
//  Line each cup with dough, fill, close: the thin rims meet all the way
//  around, join the two halves and pinch off the extra dough.
//
//  Coordinates (as printed): Z up, hinge axis along X at y = 0, z = zh.
//  Half A (thin trim rim) is on +Y, half B (wider flat rim) on -Y.
//  Letters in [brackets] match the diagram.
// =====================================================================

/* [Coxinha] */
cox_w        = 70;        // [A] finished width at the widest point; length follows

/* [Trim rim] */
rim_a        = 0.8;       // [C] width of the thin trim rim
rim_b        = 1.8;       // flat rim it closes against (wider, for hinge play)
wall         = 4;         // thinnest side wall

/* [Body] */
floor_t      = 2.4;       // under the deepest point
scrap_gap    = 9;         // from hinge line to cup wall, room for scraps
handle_l     = 18;        // [D]
handle_w     = 44;
handle_t     = 10;
beam_h       = 20;        // bar joining the hinges to the cup

/* [Hinge - same as the other molds] */
hinge_clear  = 0.3;
hinge_preload= 0.3;
knuckle_r    = 5;
knuckle_a    = 5;
knuckle_b    = 8;

/* [Dough cutter] */
// Cuts one flat piece that lines one half, so each coxinha needs two.
dough_extra  = 4;         // dough left standing past the rim, all around
cut_h        = 15;
cut_wall     = 1.6;       // tapers to cut_edge on the outside
cut_edge     = 0.5;
grip_w       = 6;
grip_h       = 3;

/* [Output] */
part         = "both";    // [both, a, b, cutter]
close_angle  = 0;         // 0 = open as printed, 180 = closed (preview only)

/* [Hidden] */
$fn  = 96;
eps  = 0.01;
k    = cox_w/70;                       // everything about the teardrop scales
base = -31*k;                          // flat end, so the coxinha can stand
tip  = 57*k;
xmid = (base + tip)/2;
H    = cox_w/2 + floor_t;              // rim height
zh   = H - hinge_preload/2;
yc   = scrap_gap + wall + cox_w/2;     // middle of the cup
yfar = yc + cox_w/2 + wall;
low_h = H - 12;
face = 0.4;
rad  = hinge_clear*sqrt(2);
cone_r = 3.3;
cone_h = 2.7;
kx     = (tip - base)/2 + wall + 4;
kx_b   = kx + knuckle_a + face;
kx_a2  = kx_b + knuckle_b + face;
kx_end = kx_a2 + knuckle_a;
arm_y0 = knuckle_r + 1;
arm_y1 = zh - knuckle_r*sqrt(2) + 5;

assert(cox_w >= 45, "too small for this hinge; 45 mm or more");
echo(str("COXINHA ", cox_w, " wide x ", tip - base, " long, mold ", 2*kx_end, " x ", 2*(yfar + handle_l), " x ", zh + knuckle_r));

// ---------- teardrop ------------------------------------------------------
function bez(a, b, c, d, t) = pow(1-t,3)*a + 3*t*pow(1-t,2)*b + 3*t*t*(1-t)*c + pow(t,3)*d;
q0 = 35*[cos(45), sin(45)];
q3 = [52, 0] + 5*[cos(60), sin(60)];
upper = concat([for (a = [180:-3:48]) 35*[cos(a), sin(a)]],
               [for (i = [0:24]) bez(q0, q0 + 14*[cos(45), -sin(45)], q3 - 10*[sin(60), -cos(60)], q3, i/24)],
               [for (a = [55:-5:0]) [52, 0] + 5*[cos(a), sin(a)]]);
// full outline, centered on x = 0
module drop() translate([-xmid, 0]) scale(k)
    offset(r = 7) offset(delta = -7) union() {
        intersection() {
            polygon(concat(upper, [for (i = [len(upper)-2:-1:1]) [upper[i][0], -upper[i][1]]]));
            translate([-31, -50]) square([200, 100]);
        }
    }
// the rounding above would blunt the tip, so add the tip back
module outline(o = 0) offset(r = o) union() {
    drop();
    translate([-xmid, 0]) scale(k) intersection() {
        polygon(concat(upper, [for (i = [len(upper)-2:-1:1]) [upper[i][0], -upper[i][1]]]));
        translate([0, -50]) square([200, 100]);
    }
}
module cup() translate([0, yc, H]) rotate([0, 90, 0]) rotate_extrude($fn = 180)
    intersection() { rotate(90) outline(); translate([0, -200]) square([200, 400]); }

// ---------- hinge ---------------------------------------------------------
module knuckle(x, w) {
    c = knuckle_r*sqrt(2);
    translate([x, 0, 0]) rotate([90, 0, 90]) linear_extrude(w) {
        translate([0, zh]) circle(knuckle_r);
        hull() {
            translate([0, zh]) circle(knuckle_r);
            translate([zh - c, 0]) square([arm_y1 - (zh - c), low_h]);
        }
    }
}
module cone(x, dir, grow = 0)
    translate([x - dir, 0, zh]) rotate([0, dir*90, 0])
        cylinder(r1 = cone_r + 1 + grow, r2 = cone_r - cone_h, h = cone_h + 1 + grow);
module hinge_a() {
    knuckle(kx, knuckle_a);
    knuckle(kx_a2, knuckle_a);
    intersection() {
        union() { cone(kx + knuckle_a, 1); cone(kx_a2, -1); }
        translate([kx + 1, -20, 0]) cube([kx_end - kx - 2, 40, 90]);
    }
}
module hinge_b() difference() {
    knuckle(kx_b, knuckle_b);
    cone(kx + knuckle_a, 1, rad);
    cone(kx_a2, -1, rad);
}

// ---------- one half, always modelled on +Y -------------------------------
module half(is_a) {
    rim = is_a ? rim_a : rim_b;
    drop_h = wall - rim;
    difference() {
        union() {
            translate([0, yc, 0]) {
                linear_extrude(H - drop_h) outline(wall);
                // outside of the rim slopes away so scraps fall clear
                for (i = [0:7]) translate([0, 0, H - drop_h - eps])
                    linear_extrude(drop_h*(i + 1)/8 + eps) outline(wall - drop_h*(i + 1)/8);
            }
            translate([-kx_end, arm_y0, 0]) cube([2*kx_end, arm_y1 - arm_y0, beam_h]);
            translate([-xmid, 0, 0]) linear_extrude(handle_t) hull() {   // in line with the widest part
                translate([-handle_w/2, yfar - 14]) square([handle_w, 1]);
                for (s = [-1, 1]) translate([s*(handle_w/2 - 8), yfar + handle_l - 8]) circle(8);
            }
        }
        cup();
    }
    for (m = [0, 1]) mirror([m, 0, 0]) if (is_a) hinge_a(); else hinge_b();
}
module half_a() half(true);
module half_b() translate([0, 0, zh]) rotate([-close_angle, 0, 0]) translate([0, 0, -zh])
    mirror([0, 1, 0]) half(false);

// ---------- dough cutter --------------------------------------------------
// The cup surface unrolled flat: distance along the bottom of the cup one way,
// half the distance around the cup to each side. Same area as the cup itself.
prof = concat([[-31, 0], [-31, sqrt(35*35 - 31*31)]], [for (p = upper) if (p[0] > -31) p]);
function run(i) = i == 0 ? 0 : run(i - 1) + norm(prof[i] - prof[i-1]);
flat = [for (i = [0:len(prof)-1]) k*[run(i), PI/2*prof[i][1]]];
flat_w = max([for (q = flat) q[1]]);
x_wide = [for (q = flat) if (q[1] == flat_w) q[0]][0];
module dough(o = 0) offset(r = dough_extra + o)
    polygon(concat(flat, [for (i = [len(flat)-2:-1:1]) [flat[i][0], -flat[i][1]]]));
module cutter() {                  // rim down, cutting edge up
    echo(str("CUTTER: dough ", 2*(flat_w + dough_extra), " wide x ", flat[len(flat)-1][0] + 2*dough_extra, " long"));
    difference() {
        union() {
            linear_extrude(grip_h) dough(grip_w);
            linear_extrude(cut_h - 5) dough(cut_wall);
            for (i = [0:9]) linear_extrude(cut_h - 5 + (i + 1)*0.5)
                dough(cut_wall - (cut_wall - cut_edge)*(i + 1)/10);
        }
        translate([0, 0, -1]) linear_extrude(cut_h + 2) dough();
    }
    w = flat_w + dough_extra + 0.8;
    translate([x_wide - 5, -w, 0]) cube([10, 2*w, grip_h]);
}

if (part == "cutter") cutter();
else if (part == "a") half_a();
else if (part == "b") half_b();
else { color("Goldenrod") half_a(); color("SteelBlue") half_b(); }
