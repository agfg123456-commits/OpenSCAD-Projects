// =====================================================================
//  Dad's rissol press - ridged edge, deep concave bowl, trims the dough
//  Three sizes. Print in place, open and flat, no supports. Units mm.
//
//  Around the edge, from the bowl outwards:
//    ridge band  - interlocking ridges press and seal the dough
//    trim edge   - a thin raised edge that pinches off the extra dough
//  The trim edge is flat (not wavy) so it meets the other half all the way
//  around even with a little hinge play.
//
//  Coordinates (as printed): Z up, hinge axis along X at y = 0, z = zh.
//  Half A (trim edge) is on +Y, half B (flat land) on -Y.
//  Letters in [brackets] match the measurement diagram.
// =====================================================================

/* [Size] */
size         = "medium";  // [small, medium, leitao, custom]
custom_d     = 136.5;     // used when size = custom
custom_depth = 18;

/* [Edge] */
band         = 7;         // [C] ridge band width, bowl to trim edge
ridges       = 16;        // ridges on each half
ridge_h      = 3;         // [D] ridge height, valley to crest
seal_gap     = 1.5;       // [E] thickness left for the sealed dough
edge_t       = 0.5;       // [F] width of the trim edge tip

/* [Body] */
bowl_shape   = 2.5;       // 2 = round bowl, higher = flatter bottom
floor_t      = 2.4;       // thinnest point under the bowl
handle_l     = 22;        // [G]
handle_t     = 8;         // [H]

/* [Hinge - same as the first molds] */
hinge_clear  = 0.3;
hinge_preload= 0.3;
knuckle_r    = 5;
knuckle_a    = 5;
knuckle_b    = 8;

/* [Dough cutter] */
dough_extra  = 12;        // cutter is this much bigger than the press, all around
cut_h        = 15;
cut_wall     = 1.6;
grip_w       = 6;
grip_h       = 3;

/* [Output] */
part         = "both";    // [both, a, b, cutter]
close_angle  = 0;         // 0 = open as printed, 180 = closed (preview only)

/* [Hidden] */
$fn   = 96;
eps   = 0.01;
dia   = size == "small"  ? 117.5            // [A] 4 5/8 in, halfway between his two
      : size == "medium" ? 136.5            //     5 3/8 in, same as his big one
      : size == "leitao" ? 152.4            //     6 in
      : custom_d;
depth = size == "small"  ? 16               // [B] bowl depth, each half
      : size == "medium" ? 18
      : size == "leitao" ? 20
      : custom_depth;
land_extra = 0.8;
R      = dia/2;
rp     = R - band;                              // bowl radius
y0     = 0.5;
half_h = depth + floor_t;
zh     = half_h + seal_gap/2 - hinge_preload/2; // hinge axis height
low_h  = half_h - 4;                            // hinge arms, leave room for scraps
face   = 0.4;
rad    = hinge_clear * sqrt(2);
cone_r = 3.3;
cone_h = 2.7;
kx     = R + 4;
kx_b   = kx + knuckle_a + face;
kx_a2  = kx_b + knuckle_b + face;
kx_end = kx_a2 + knuckle_a;
arm_y0 = knuckle_r + 1;
arm_y1 = zh - knuckle_r*sqrt(2) + 5;
under  = 10;                                    // 45 deg undercut below the rim

assert(band >= 4, "ridge band too narrow to seal");
assert(handle_t <= low_h, "handles would trap the scrap dough");

echo(str("PRESS ", size, ": dia ", dia, " depth ", depth, " bowl dia ", 2*rp,
         " height ", half_h, " hinge ", zh, " width ", 2*kx_end,
         " length ", 2*(R + handle_l), " dough ", dia + 2*dough_extra));

// ---------- pressing surface ---------------------------------------------
function ss(a, b, x) = let (t = min(1, max(0, (x - a)/(b - a)))) t*t*(3 - 2*t);
// rounded, flat-topped ridge: +-1
function ridge(u) = let (s = 1.5*sin(360*ridges*u)) s / pow(1 + pow(abs(s), 4), 0.25)
                    / (1.5 / pow(1 + pow(1.5, 4), 0.25));
// ridges fade out just before the trim edge, at the bowl lip and at the hinge
function fade(r, y) = ss(rp - 1.5, rp + 0.5, r) * (1 - ss(R - 2, R - 0.9, r)) * ss(1, 6, y);
function bowl(r) = r >= rp ? 0 : -depth * (1 - pow(r/rp, bowl_shape));

// radii of the surface grid; every ring starts and ends exactly on y = y0
function rings(is_a) = concat(
    [1], [for (k = [1:18]) rp*k/20], [(0.9*rp + rp - 1.5)/2],
    [rp - 1.5, rp - 0.75, rp, rp + 0.5],
    [R - 2, R - 1.5, R - 0.9],
    is_a ? [R, R + edge_t] : [R + edge_t + land_extra]);

module body(is_a) {
    rs = rings(is_a);
    nr = len(rs);
    nt = ridges * 12;
    ro = rs[nr - 1];
    // point at ring radius r, step j along the half circle, height z
    function th(r, j) = let (t0 = asin(y0/r)) t0 + (180 - 2*t0)*j/nt;
    function ztop(r, j) = half_h + bowl(r)
        + (is_a ? 1 : -1) * ridge_h/2 * ridge(j/nt) * fade(r, r*sin(th(r, j)))
        + (is_a && r >= R ? seal_gap : 0);
    function at(r, j, z) = [r*cos(th(r, j)), r*sin(th(r, j)), z];
    top = [for (r = rs) for (j = [0:nt]) at(r, j, ztop(r, j))];
    low = [for (j = [0:nt]) at(ro, j, under)];
    bot = [for (j = [0:nt]) at(ro - under, j, 0)];
    n  = nt + 1;
    L  = nr*n;          // first index of low ring
    B  = L + n;         // first index of bottom ring
    function quad(a, b, c, d) = [[a, b, c], [a, c, d]];
    polyhedron(points = concat(top, low, bot), faces = concat(
        [[for (j = [nt:-1:0]) j]],                                   // bowl center
        [for (i = [0:nr-2], j = [0:nt-1])
            each quad(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j)],      // top surface
        [for (j = [0:nt-1])
            each quad((nr-1)*n+j, (nr-1)*n+j+1, L+j+1, L+j)],        // rim side
        [for (j = [0:nt-1]) each quad(L+j, L+j+1, B+j+1, B+j)],      // undercut
        [[for (j = [0:nt]) B + j]],                                  // bed
        [concat([for (i = [0:nr-1]) i*n], [L, B, B+nt, L+nt],        // hinge side
                [for (i = [nr-1:-1:0]) i*n + nt])]
    ), convexity = 10);
}

// everything that must stay below / outside the pressing surface
module bowl_space() rotate_extrude($fn = 180)
    polygon(concat([[0, half_h + 20], [0, half_h - depth]],
        [for (k = [1:20]) let (r = rp*k/20) [r, half_h + bowl(r)]],
        [[rp, half_h + 20]]));

module handle() linear_extrude(handle_t) hull() {
    translate([-0.30*dia, R*0.75]) square([0.60*dia, 1]);
    for (s = [-1, 1]) translate([s*(0.21*dia - 8), R + handle_l - 8]) circle(8);
}

// ---------- hinge --------------------------------------------------------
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
module cone(x, dir, grow = 0)
    translate([x - dir*1, 0, zh]) rotate([0, dir*90, 0])
        cylinder(r1 = cone_r + 1 + grow, r2 = cone_r - cone_h, h = cone_h + 1 + grow);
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
    body(is_a);
    difference() {
        union() {
            handle();
            for (m = [0, 1]) mirror([m, 0, 0]) translate([R - 14, arm_y0, 0])
                cube([kx_end - R + 14, arm_y1 - arm_y0, low_h]);
        }
        bowl_space();
    }
    for (m = [0, 1]) mirror([m, 0, 0]) if (is_a) hinge_a(); else hinge_b();
}
module half_a() half(true);
module half_b()
    translate([0, 0, zh]) rotate([-close_angle, 0, 0]) translate([0, 0, -zh])
        mirror([0, 1, 0]) half(false);

// ---------- dough cutter (rim down, cutting edge up) ---------------------
module cutter() {
    r = R + dough_extra;
    $fn = 180;
    rotate_extrude() polygon([[r, 0], [r + grip_w, 0], [r + grip_w, grip_h],
        [r + cut_wall, grip_h], [r + cut_wall, cut_h - 5], [r + edge_t, cut_h], [r, cut_h]]);
    translate([-r - 0.8, -5, 0]) cube([2*r + 1.6, 10, grip_h]);
}

if (part == "a") half_a();
else if (part == "b") half_b();
else if (part == "cutter") cutter();
else { color("Goldenrod") half_a(); color("SteelBlue") half_b(); }
