// =====================================================================
//  L-shaped "wicker" basket for a wire corner shelf
//  Printed in 5 pieces and locked together with printed keys. Every piece
//  has one side <= 168 mm so it clears the 18 x 28 mm wipe area that
//  Bambu Studio blocks off in the front-left corner of the P1S plate.
//  Straight (untapered) walls.
//
//  Shelf footprint (from the sketch, INCHES):
//
//        +-------------- 20 --------------+
//        |          :          :          |
//     10 |    p1    :    p2    :    p3    |
//        |          :          :          |
//        +------ 10 ------+....:..........| 20
//                         |       p4      |
//                      10 |...............|
//                         |       p5      |
//                         +----- 10 ------+
//
//  p1 = left end (handle), p2 = back middle (holds the inside corner),
//  p3 = back-right corner, p4 = front-arm middle, p5 = front end (handle).
//
//  All units mm. Z up, the basket sits on its floor at z = 0.
//  X to the right, Y to the back (away from you, as in the sketch).
//  The basket's outer corner (x=0, y=0 in the sketch's bottom-left notch
//  bounding box) is the origin; the notch is the empty x<254, y<254 area.
//
//  Woven texture: the outside of every wall is a height field
//  (rows of twisted "water hyacinth" strands, a wrapped rim, a rope frame
//  around each handle). The height field is limited to 45 degree undersides
//  so the outside prints without supports. The inside is smooth.
//
//  Select what to render with `part` (or the Customizer).
// =====================================================================

/* [What to render] */
// p1..p5: the five basket pieces (see the sketch above)
part = "assembly"; // [assembly, p1, p2, p3, p4, p5, keys_wall, keys_floor, wall_key, floor_key, joint_test]
// Mirror the whole basket (if the shelf's notch is on the other side)
mirror_L = false;
// Texture resolution. "draft" for quick previews, "final" for STL export
quality = "final"; // [draft, final]

/* [Shelf / overall size] */
shelf_length_in = 20;   // long outside edges of the L
shelf_arm_in    = 10;   // width of each arm of the L
height_in       = 6.5;  // basket height
side_clearance  = 3;    // mm the basket stays inside the shelf outline, each side

/* [Walls] */
texture_depth   = 3.0;  // how far the weave stands out from the core wall
core_wall       = 2.4;  // smooth structural wall behind the weave
floor_thickness = 2.8;  // floor keys sit in pockets 1.8 deep in its underside
outer_radius    = 12;   // rounding of the outside (convex) corners
inner_radius    = 3;    // rounding of the notch (concave) corner
rim_lip         = 3;    // stiffening lip on the inside of the top rim

/* [Weave] */
strand_pitch    = 28;   // length of one twist along a row (approx.)
row_height      = 16;   // height of one woven row (approx.)
strand_tilt     = 24;   // degrees, alternates every row (herringbone)
rim_height      = 14;   // wrapped rim band at the top
wrap_pitch      = 8;    // spacing of the rim wraps (approx.)
wrap_tilt       = 65;   // degrees
base_band       = 5;    // plain band at the very bottom (clean first layers)

/* [Shelf posts] */
// Round posts at the 5 outside corners of the L (inside the 20"/10" measurements).
// The two end pieces move inward to clear them, the middle pieces get shorter by the
// same amount, and the back-right corner gets a rounded notch around its post.
posts           = true;
post_diameter   = 1.125*25.4;
post_gap        = 2.4;  // minimum clearance around each post

/* [Handles] */
handles         = true; // one on each short end (pieces p1 and p5)
handle_width    = 100;
handle_height   = 36;
handle_radius   = 8;
handle_frame    = 6;    // rope frame around the opening

/* [Joints] */
key_tol         = 0.2;  // clearance per side between key and socket
boss_width      = 36;   // joint boss on the inside of the walls
boss_depth      = 10;
floor_key_tol   = 0.1;  // floor bow-tie keys: snug press fit from underneath

// ---------------------------------------------------------------------
//  Derived values (no need to edit below)
// ---------------------------------------------------------------------
IN  = 25.4;
Lt  = shelf_length_in*IN - 2*side_clearance;   // overall outside size (502)
Wa  = shelf_arm_in*IN    - 2*side_clearance;   // arm width (248)
H   = height_in*IN;                            // 165.1
td  = texture_depth;
tw  = core_wall;
N0  = Lt - Wa;                                 // notch corner (254)
X1  = Lt/3;                                    // seam p1|p2 (plane x = X1)
X2  = 2*Lt/3;                                  // seam p2|p3 (plane x = X2, ends on seam Ys)
Ys  = Lt/2;                                    // seam p2,p3|p4 (plane y = Ys)
Y4  = Lt/4;                                    // seam p4|p5 (plane y = Y4)
wall_t = td + tw;                              // envelope -> cavity

du  = quality == "final" ? 1.25 : 4;           // texture grid along the wall
dz  = quality == "final" ? 1.0  : 3;           // texture grid vertically
$fa = 4; $fs = quality == "final" ? 0.8 : 2;

// key cross section (u across the seam, v into the boss, flat at v = 0)
ku  = 12;      // half length of the key (24 long)
kh  = 6.5;     // height at the ends
kw  = 3.2;     // height at the waist
kf  = 3;       // half length of the flat waist
s0  = 1.0;     // gap between wall face and socket


// ---------------------------------------------------------------------
//  2D outlines
// ---------------------------------------------------------------------
L_pts = [[N0,0],[Lt,0],[Lt,Lt],[0,Lt],[0,N0],[N0,N0]];

module envelope2d()
    offset(r = outer_radius) offset(delta = -outer_radius)
        offset(r = -inner_radius) offset(delta = inner_radius)
            polygon(L_pts);

module inset2d(d) offset(r = -d) envelope2d();

// ---------------------------------------------------------------------
//  Wall path: centre line of the core wall's OUTER face, CCW from above.
//  Arc-length parameter u runs around the whole basket.
// ---------------------------------------------------------------------
Vc = [[N0+td, td], [Lt-td, td], [Lt-td, Lt-td], [td, Lt-td], [td, N0+td], [N0+td, N0+td]];
R1 = outer_radius - td;
R2 = inner_radius + td;
Rv = [R1, R1, R1, R1, R1, R2];

function unit(v)      = v / norm(v);
function lft(d)       = [-d[1], d[0]];
function cross2(a, b) = a[0]*b[1] - a[1]*b[0];
function vin(i)  = unit(Vc[i] - Vc[(i+5)%6]);
function vout(i) = unit(Vc[(i+1)%6] - Vc[i]);
function tin(i)  = Vc[i] - Rv[i]*vin(i);
function tout(i) = Vc[i] + Rv[i]*vout(i);
function cvx(i)  = cross2(vin(i), vout(i)) > 0;
function ctr(i)  = tin(i) + (cvx(i) ? 1 : -1) * Rv[i] * lft(vin(i));

// [type, length, ...]  line: p0, dir   arc: centre, R, start angle, +1 ccw / -1 cw
SEG = [for (i = [0:5]) let(j = (i+1)%6) each [
        ["L", norm(tin(j) - tout(i)), tout(i), vout(i)],
        ["A", Rv[j]*PI/2, ctr(j), Rv[j],
              atan2(tin(j)[1]-ctr(j)[1], tin(j)[0]-ctr(j)[0]), cvx(j) ? 1 : -1]
      ]];
CUM = [for (i = 0, s = 0; i <= len(SEG); s = s + (i < len(SEG) ? SEG[i][1] : 0), i = i + 1) s];
P   = CUM[len(SEG)];                            // total path length

function umod(u) = u - P*floor(u/P);
function seg_of(u, i = 0) = (i < len(SEG)-1 && CUM[i+1] <= u) ? seg_of(u, i+1) : i;

// returns [point, outward normal]
function pos(u0) =
    let(u = umod(u0), i = seg_of(u), s = u - CUM[i], g = SEG[i])
    g[0] == "L"
      ? [g[2] + g[3]*s, [g[3][1], -g[3][0]]]
      : let(a = g[4] + g[5]*s/g[3]*180/PI, rd = [cos(a), sin(a)])
        [g[2] + g[3]*rd, g[5]*rd];

// u where line segment k reaches the point's projection
function u_on(k, p) = CUM[k] + (p - SEG[k][2]) * SEG[k][3];

// seams, in path order (line segments: 0 front, 2 right, 4 back, 6 left, 8 notch-x, 10 notch-y)
u_r4 = u_on(2,  [Lt-td, Y4]);     // right wall, seam p4|p5
u_r3 = u_on(2,  [Lt-td, Ys]);     // right wall, seam p3|p4
u_b2 = u_on(4,  [X2, Lt-td]);     // back wall,  seam p2|p3
u_b1 = u_on(4,  [X1, Lt-td]);     // back wall,  seam p1|p2
u_n1 = u_on(8,  [X1, N0+td]);     // notch wall, seam p1|p2
u_n3 = u_on(10, [N0+td, Ys]);     // notch wall, seam p2|p4
u_n4 = u_on(10, [N0+td, Y4]);     // notch wall, seam p4|p5

// handle centres (middle of the two short end walls)
u_h1 = CUM[0] + SEG[0][1]/2;      // front end, piece p5
u_h4 = CUM[6] + SEG[6][1]/2;      // left end,  piece p1
HC   = handles ? [u_h1, u_h4] : [];
h_top = H - rim_height - handle_frame - 0.5;   // top edge of handle opening
h_zc  = h_top - handle_height/2;

// ---------------------------------------------------------------------
//  Weave height field  h(u, z)  in [0, td], measured outward from the core
// ---------------------------------------------------------------------
NT     = round(P/strand_pitch);  pitch  = P/NT;      // seamless all the way round
NW     = round(P/wrap_pitch);    wpitch = P/NW;

// The end pieces p1 / p5 keep their original shape and are moved inward by end_shift.
// It is a whole number of weave twists, so the pattern still lines up across the seams.
s_min     = post_diameter + post_gap - side_clearance;
end_shift = !posts ? 0 : (pitch >= s_min ? pitch : pitch*ceil(s_min/pitch));
SX1 = X1 + end_shift;                          // seam p1|p2 where it ends up
SY4 = Y4 + end_shift;                          // seam p4|p5 where it ends up
post_c = Lt + side_clearance - post_diameter/2;   // back-right post centre (x = y)
cove_r = post_diameter/2 + post_gap;
// same seams on the middle pieces, after the ends moved in
u_bS  = u_on(4,  [SX1, Lt-td]);
u_nS1 = u_on(8,  [SX1, N0+td]);
u_rS4 = u_on(2,  [Lt-td, SY4]);
u_nS4 = u_on(10, [N0+td, SY4]);

z_r0   = base_band;
z_r1   = H - rim_height;
nrows  = max(1, round((z_r1 - z_r0)/row_height));
row_h  = (z_r1 - z_r0)/nrows;
la     = pitch*0.62;             // strand twist half length
lb     = row_h*0.50;             // strand twist half height
wa     = (rim_height/2)/sin(wrap_tilt);
wb     = wpitch*0.6;
fgap   = 1.2;                    // groove between handle frame and weave

function lens(x, y, a, b, c, th) =
    let(p = x*cos(th) + y*sin(th), q = -x*sin(th) + y*cos(th),
        t = 1 - (p/a)*(p/a) - (q/b)*(q/b))
    t > 0 ? c*sqrt(t) : 0;

function rows_h(u, z) =
    let(r0 = floor((z - z_r0)/row_h))
    max([0, for (r = [r0-1 : r0+1]) if (r >= 0 && r < nrows)
             let(zc = z_r0 + (r + 0.5)*row_h, sg = (r % 2 == 0) ? 1 : -1,
                 off = (r % 2)*pitch/2, i0 = round((u - off)/pitch))
             for (i = [i0-1 : i0+1]) lens(u - (off + i*pitch), z - zc, la, lb, td, sg*strand_tilt)]);

function rim_hf(u, z) =
    z < z_r1 - 2 ? 0 :
    let(zc = H - rim_height/2, t = (z - zc)/(rim_height/2),
        core = abs(t) < 1 ? td*0.72*sqrt(1 - t*t) : 0, i0 = round(u/wpitch))
    max([core, for (i = [i0-2 : i0+2]) lens(u - i*wpitch, z - zc, wa, wb, td, wrap_tilt)]);

function sd_rr(x, y, hw, hh, r) =
    let(qx = abs(x) - (hw - r), qy = abs(y) - (hh - r))
    norm([max(qx, 0), max(qy, 0)]) + min(max(qx, qy), 0) - r;

function handle_d(u, z) =
    min([1e9, for (c = HC) for (k = [-1:1])
            sd_rr(u - (c + k*P), z - h_zc, handle_width/2, handle_height/2, handle_radius)]);

function tex(u0, z) =
    let(u    = umod(u0),
        d    = handle_d(u, z),
        base = z < base_band ? td - max(0, 0.6 - z) : 0,
        fh   = d < 0 ? td
             : d <= handle_frame
                 ? td*0.95*sqrt(max(0, 1 - pow((d - handle_frame/2)/(handle_frame/2), 2)))
                   * (0.84 + 0.16*cos(360*(u + z)/9))
                 : 0,
        rw   = d < handle_frame + fgap ? 0 : rows_h(u, z),
        rm   = rim_hf(u, z))
    min(td, max(base, rw, rm, fh));

// ---------------------------------------------------------------------
//  Textured wall ("skin") between path positions u0 .. u1.
//  Solid from the smooth inner face to the woven outer face, full height.
//  Undersides are limited to 45 deg by a downward max-filter per column.
// ---------------------------------------------------------------------
module skin(u0, u1) {
    n  = max(1, ceil((u1 - u0)/du));
    m  = ceil(H/dz);
    zs = [for (k = [0:m]) H*k/m];
    W  = ceil(td/(H/m)) + 1;
    cols = [for (i = [0:n])
              let(u  = u0 + (u1 - u0)*i/n,
                  pn = pos(u),
                  hc = [for (z = zs) tex(u, z)],
                  hf = [for (k = [0:m]) max([for (j = [k : min(m, k + W)]) hc[j] - (zs[j] - zs[k])])])
              [pn[0], pn[1], hf]];
    NO = (n+1)*(m+1);
    pts = concat(
        [for (i = [0:n]) for (k = [0:m])
            let(p = cols[i][0], nn = cols[i][1], h = cols[i][2][k])
            [p[0] + nn[0]*h, p[1] + nn[1]*h, zs[k]]],
        [for (i = [0:n]) let(p = cols[i][0], nn = cols[i][1]) each
            [[p[0] - nn[0]*tw, p[1] - nn[1]*tw, 0], [p[0] - nn[0]*tw, p[1] - nn[1]*tw, H]]]);
    // index helpers: outer o(i,k) = i*(m+1)+k ; inner bottom NO+2i, inner top NO+2i+1
    faces = concat(
        [for (i = [0:n-1]) for (k = [0:m-1]) each
            let(a = i*(m+1)+k, b = a+1, c = a+m+2, d = a+m+1) [[a, b, c], [a, c, d]]],
        [for (i = [0:n-1]) each
            let(b0 = NO+2*i, t0 = b0+1, b1 = b0+2, t1 = b0+3) [[b0, b1, t1], [b0, t1, t0]]],
        [for (i = [0:n-1]) each
            let(o0 = i*(m+1)+m, o1 = o0+m+1, t0 = NO+2*i+1, t1 = t0+2) [[o0, t0, t1], [o0, t1, o1]]],
        [for (i = [0:n-1]) each
            let(o0 = i*(m+1), o1 = o0+m+1, b0 = NO+2*i, b1 = b0+2) [[o0, o1, b1], [o0, b1, b0]]],
        [concat([NO+1], [for (k = [m:-1:0]) k], [NO])],
        [concat([NO+2*n], [for (k = [0:m]) n*(m+1)+k], [NO+2*n+1])]);
    polyhedron(points = pts, faces = faces, convexity = 6);
}

// ---------------------------------------------------------------------
//  Joints
// ---------------------------------------------------------------------
module key_profile()
    polygon([[-ku, 0], [ku, 0], [ku, kh], [kf, kw], [-kf, kw], [-ku, kh]]);

module socket_profile() offset(delta = key_tol) key_profile();

// local frame: origin on the wall's inner face at the seam, +v pointing into the basket
module at_joint(o, w) translate(o) rotate(atan2(w[1], w[0]) - 90) children();

// [origin, inward direction, socket offset]
J_NOT3  = [[N0 + wall_t, Ys], [ 1, 0], s0];   // seam Ys, notch wall (in the corner block)
function joints_at(jx, jy) = [
    [[jx, Lt - wall_t], [0, -1], s0],         // seam X1, back wall
    [[jx, N0 + wall_t], [0,  1], s0],         // seam X1, notch wall
    [[X2, Lt - wall_t], [0, -1], s0],         // seam X2, back wall
    [[Lt - wall_t, Ys], [-1, 0], s0],         // seam Ys, right wall
    [[Lt - wall_t, jy], [-1, 0], s0],         // seam Y4, right wall
    [[N0 + wall_t, jy], [ 1, 0], s0],         // seam Y4, notch wall
    J_NOT3];
JOINTS     = joints_at(SX1, SY4);             // as assembled
JOINTS_END = joints_at(X1, Y4);               // in the end pieces' own (unshifted) frame

module boss2d() {
    b = boss_width/2; c = 3;
    polygon([[-b, -0.5], [b, -0.5], [b, boss_depth - c], [b - c, boss_depth],
             [-b + c, boss_depth], [-b, boss_depth - c]]);
}

// block wrapping the inside (notch) corner; holds the socket of seam Ys there
cb_lo = Ys - boss_width/2;
cb_hi = N0 + wall_t + s0 + kh + key_tol + 3.8;
cb_in = N0 + td + 0.5;
module corner_block2d() {
    // ring that fills the hairline gap between the block and the rounded notch wall
    translate([N0 - inner_radius, N0 - inner_radius])
        difference() { circle(r = inner_radius + wall_t + 1.5); circle(r = inner_radius + td + 0.3); }
    polygon([[cb_lo, cb_in], [cb_lo, cb_hi - 3], [cb_lo + 3, cb_hi], [cb_hi - 3, cb_hi],
             [cb_hi, cb_hi - 3], [cb_hi, cb_lo + 3], [cb_hi - 3, cb_lo], [cb_in, cb_lo],
             [cb_in, cb_in]]);
}

// floor joints: flat bow-tie ("butterfly") keys pressed into pockets in the
// UNDERSIDE of the floor. Nothing stands up inside, nothing sticks out below.
fk_in  = N0 + wall_t + boss_depth;            // first clear spot past a notch-wall boss
fk_out = Lt - wall_t - boss_depth;            // last clear spot before an outer-wall boss
function spread(a, b, n) = [for (k = [1:n]) a + (b - a)*k/(n + 1)];
function fkeys_at(jx, jy) = concat(
    [for (y = spread(fk_in, fk_out, 3)) [[jx, y], [0, 1]]],          // seam X1
    [for (y = spread(Ys, fk_out, 3))    [[X2, y], [0, 1]]],          // seam X2 (from the T)
    [for (x = concat([(cb_hi + X2)/2], spread(X2, fk_out, 2))) [[x, Ys], [1, 0]]],  // seam Ys, clear of the T
    [for (x = spread(fk_in, fk_out, 3)) [[x, jy], [1, 0]]]);         // seam Y4
FKEYS     = fkeys_at(SX1, SY4);
FKEYS_END = fkeys_at(X1, Y4);
fk_depth = floor_thickness - 1.0;     // pocket depth, leaves 1 mm of floor above
fk_thick = fk_depth - 0.2;            // key sits 0.2 mm up inside the pocket

module bowtie2d()
    offset(r = 1) offset(delta = -1)
        polygon([[-25, -12], [-4, -6], [4, -6], [25, -12], [25, 12], [4, 6], [-4, 6], [-25, 12]]);

module joint_solids(J) {
    for (j = J) if (j != J_NOT3)
        at_joint(j[0], j[1]) linear_extrude(H) boss2d();
    linear_extrude(H) corner_block2d();
}

module joint_sockets(J, FK) {
    for (j = J)
        at_joint(j[0], j[1]) translate([0, j[2], 1]) linear_extrude(H) socket_profile();
    for (p = FK) at_joint(p[0], p[1]) {
        translate([0, 0, -1]) linear_extrude(1 + fk_depth) offset(delta = floor_key_tol) bowtie2d();
        // flared mouth so elephant's foot on the first layers doesn't close the pocket
        translate([0, 0, -1]) linear_extrude(1.4) offset(delta = floor_key_tol + 0.3) bowtie2d();
    }
}

wall_key_len  = H - 1 - 0.3;

// key lying on its flat face, ready to print
module key(len) {
    c = 0.6;  // stepped lead-in on both ends (no hull: it would fill the waist)
    rotate([90, 0, 0]) translate([0, 0, -len/2])
    union() {
        translate([0, 0, c]) linear_extrude(len - 2*c) key_profile();
        linear_extrude(len) translate([0, -c/2]) offset(delta = -c/2) key_profile();
    }
}

// ---------------------------------------------------------------------
//  Interior parts: floor, rim lip, joint bosses
// ---------------------------------------------------------------------
module lip() {
    steps = 6;
    z0 = H - 2 - rim_lip;
    for (i = [0 : steps - 1])
        translate([0, 0, z0 + i*rim_lip/steps])
            linear_extrude(H - (z0 + i*rim_lip/steps))
                difference() {
                    inset2d(wall_t - 0.3);
                    inset2d(wall_t + (i + 1)*rim_lip/steps);
                }
}

module interior(J = JOINTS, FK = FKEYS) {
    difference() {
        union() {
            linear_extrude(floor_thickness) inset2d(wall_t - 0.5);
            lip();
            intersection() {
                joint_solids(J);
                linear_extrude(H) inset2d(td + 0.2);   // never past the core wall
            }
        }
        joint_sockets(J, FK);
    }
}

// rounded notch in the back-right corner around the post, with a smooth curved
// wall of the normal thickness behind it so the basket stays closed
module post_cove_wall()
    intersection() {
        translate([post_c, post_c, 0]) cylinder(r = cove_r + wall_t, h = H, $fn = 96);
        linear_extrude(H) envelope2d();
    }
module post_cove_cut()
    translate([post_c, post_c, -1]) cylinder(r = cove_r, h = H + 2, $fn = 96);

module handle_cut(u) {
    pn = pos(u);
    translate([pn[0][0], pn[0][1], h_zc])
        rotate(atan2(-pn[1][0], pn[1][1]))      // local x along the wall, +y inward
            rotate([90, 0, 0])
                linear_extrude(height = 2*(wall_t + rim_lip + 2), center = true)
                    offset(r = handle_radius) offset(delta = -handle_radius)
                        square([handle_width, handle_height], center = true);
}

// ---------------------------------------------------------------------
//  Pieces
// ---------------------------------------------------------------------
BIG = 1000;
// p1 and p5 regions are in their own original frame (they are moved in afterwards)
module region(name) {
    if (name == "p1") translate([-50, -50, -1]) cube([X1 + 50, BIG, H + 2]);
    if (name == "p2") translate([SX1, Ys, -1])  cube([X2 - SX1, BIG, H + 2]);
    if (name == "p3") translate([X2, Ys, -1])   cube([BIG, BIG, H + 2]);
    if (name == "p4") translate([-50, SY4, -1]) cube([BIG, Ys - SY4, H + 2]);
    if (name == "p5") translate([-50, -50, -1]) cube([BIG, Y4 + 50, H + 2]);
}

module piece(name) {
    // end pieces: unchanged from the original design, moved inward past the posts
    if (name == "p1") translate([end_shift, 0, 0]) difference() {
        union() { skin(u_b1, u_n1); intersection() { interior(JOINTS_END, FKEYS_END); region("p1"); } }
        if (handles) handle_cut(u_h4);
    }
    if (name == "p5") translate([0, end_shift, 0]) difference() {
        union() { skin(u_n4, u_r4 + P); intersection() { interior(JOINTS_END, FKEYS_END); region("p5"); } }
        if (handles) handle_cut(u_h1);
    }
    // middle pieces: shortened by end_shift
    if (name == "p2") union() {
        skin(u_b2, u_bS); skin(u_nS1, u_n3);
        intersection() { interior(); region("p2"); }
    }
    if (name == "p4") union() {
        skin(u_rS4, u_r3); skin(u_n3, u_nS4);
        intersection() { interior(); region("p4"); }
    }
    // corner piece: notched around the back-right post
    if (name == "p3") difference() {
        union() {
            skin(u_r3, u_b2);
            intersection() { interior(); region("p3"); }
            if (posts) post_cove_wall();
        }
        if (posts) post_cove_cut();
    }
}

// flat bow-tie floor key, prints as is
module floor_key() linear_extrude(fk_thick) bowtie2d();

module keys_wall_plate()
    for (i = [0 : len(JOINTS) - 1]) translate([(i - (len(JOINTS) - 1)/2)*(2*ku + 6), 0, 0]) key(wall_key_len);

module keys_floor_plate()
    for (i = [0 : len(FKEYS) - 1])
        translate([((i % 4) - 1.5)*56, (floor(i/4) - (ceil(len(FKEYS)/4) - 1)/2)*30, 0]) floor_key();

// small coupon to dial in key_tol before the big prints
module joint_test() {
    hgt = 25;
    for (sd = [-1, 1]) translate([sd*1.5, 0, 0])
        difference() {
            translate([sd > 0 ? 0 : -20, 0, 0]) cube([20, 14, hgt]);
            translate([0, 2.5, 1]) linear_extrude(hgt) socket_profile();
        }
    translate([0, -12, 0]) key(hgt - 1.3);
    // floor joint: two floor strips with half a bow-tie pocket each, plus a key
    for (sd = [-1, 1]) translate([sd*1.5, 40, 0])
        difference() {
            translate([sd > 0 ? 0 : -32, -16, 0]) cube([32, 32, floor_thickness]);
            translate([0, 0, -1]) linear_extrude(1 + fk_depth) offset(delta = floor_key_tol) bowtie2d();
            translate([0, 0, -1]) linear_extrude(1.4) offset(delta = floor_key_tol + 0.3) bowtie2d();
        }
    translate([0, 75, 0]) floor_key();
}

module place_part() {
    if (part == "assembly") {
        color("BurlyWood")  piece("p1");
        color("Tan")        piece("p2");
        color("Wheat")      piece("p3");
        color("Tan")        piece("p4");
        color("BurlyWood")  piece("p5");
        if (posts) color("Silver")
            // [shelf corner in basket coordinates, direction into the shelf]
            for (c = [[[-side_clearance, Lt + side_clearance], [1, -1]],
                      [[-side_clearance, N0 - side_clearance], [1,  1]],
                      [[N0 - side_clearance, -side_clearance], [1,  1]],
                      [[Lt + side_clearance, -side_clearance], [-1, 1]],
                      [[Lt + side_clearance, Lt + side_clearance], [-1, -1]]])
                translate([c[0][0] + c[1][0]*post_diameter/2, c[0][1] + c[1][1]*post_diameter/2, -40])
                    cylinder(d = post_diameter, h = H + 60, $fn = 48);
        color("SaddleBrown") {
            for (j = JOINTS) at_joint(j[0], j[1])
                translate([0, j[2], 1]) linear_extrude(wall_key_len) key_profile();
            for (p = FKEYS) at_joint(p[0], p[1])
                translate([0, 0, 0.2]) linear_extrude(fk_thick) bowtie2d();
        }
    }
    else if (part == "p1" || part == "p2" || part == "p3" || part == "p4" || part == "p5") piece(part);
    else if (part == "keys_wall")  keys_wall_plate();
    else if (part == "keys_floor") keys_floor_plate();
    else if (part == "wall_key")   key(wall_key_len);
    else if (part == "floor_key")  floor_key();
    else if (part == "joint_test") joint_test();
}

if (part != "none") { if (mirror_L) mirror([1, 0, 0]) place_part(); else place_part(); }

echo(str("Basket outside: ", Lt, " x ", Lt, " mm (arm ", Wa, ")  height ", H,
         " mm   wall path ", P, " mm,  ", NT, " twists/row, ", nrows, " rows, ", NW, " rim wraps"));
echo(str("p1 ", X1, " x ", Wa, "   p2 ", X2 - SX1, " x ", Lt - Ys, "   p3 ", Lt - X2, " x ", Lt - Ys,
         "   p4 ", Wa, " x ", Ys - SY4, "   p5 ", Wa, " x ", Y4, " mm"));
echo(str("Posts: ends moved in by ", end_shift, " mm (gap to posts ", end_shift + side_clearance - post_diameter,
         " mm), corner notch radius ", cove_r, " mm"));
echo(str("Keys: ", len(JOINTS), " x wall key ", wall_key_len, " mm, ", len(FKEYS),
         " x floor bow-tie key 50 x 24 x ", fk_thick, " mm"));
