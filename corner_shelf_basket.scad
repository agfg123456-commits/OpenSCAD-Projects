// =====================================================================
//  L-shaped "wicker" basket for a wire corner shelf
//  Printed in 3 pieces (P1S, 256 x 256 bed) and locked together with
//  printed sliding dovetail keys. Straight (untapered) walls.
//
//  Shelf footprint (from the sketch, INCHES):
//
//        +-------------- 20 --------------+
//        |                                |
//     10 |      A (left arm)   B (corner) |
//        |                                | 20
//        +------ 10 ------+               |
//                         |   C (front    |
//                      10 |      arm)     |
//                         |               |
//                         +----- 10 ------+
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
// left = piece A, corner = piece B, front = piece C
part = "assembly"; // [assembly, left, corner, front, keys, wall_key, floor_key, joint_test]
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

/* [Handles] */
handles         = true; // one on each short end (piece A and piece C)
handle_width    = 100;
handle_height   = 36;
handle_radius   = 8;
handle_frame    = 6;    // rope frame around the opening

/* [Joints] */
key_tol         = 0.2;  // clearance per side between key and socket
boss_width      = 36;   // joint boss on the inside of the walls
boss_depth      = 10;
floor_key_tol   = 0.1;  // floor bow-tie keys: snug press fit from underneath
floor_keys_per_seam = 3;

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
Xs  = Lt/2;                                    // seam A|B  (plane x = Xs)
Ys  = Lt/2;                                    // seam B|C  (plane y = Ys)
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
// inner (notch) wall socket of seam B|C sits deeper so it clears seam A|B's
s0b = max(s0, Xs + ku + 2*key_tol + 2 - (N0 + wall_t));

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
u_f2 = u_on(2,  [Lt-td, Ys]);     // right wall at seam B|C
u_f3 = u_on(4,  [Xs, Lt-td]);     // back wall at seam A|B
u_f5 = u_on(8,  [Xs, N0+td]);     // notch wall (A side) at seam A|B
u_f6 = u_on(10, [N0+td, Ys]);     // notch wall (C side) at seam B|C

// handle centres (middle of the two short end walls)
u_h1 = CUM[0] + SEG[0][1]/2;      // front end, piece C
u_h4 = CUM[6] + SEG[6][1]/2;      // left end,  piece A
HC   = handles ? [u_h1, u_h4] : [];
h_top = H - rim_height - handle_frame - 0.5;   // top edge of handle opening
h_zc  = h_top - handle_height/2;

// ---------------------------------------------------------------------
//  Weave height field  h(u, z)  in [0, td], measured outward from the core
// ---------------------------------------------------------------------
NT     = round(P/strand_pitch);  pitch  = P/NT;      // seamless all the way round
NW     = round(P/wrap_pitch);    wpitch = P/NW;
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
J_BACK  = [[Xs, Lt - wall_t], [0, -1], s0];   // seam A|B, back wall
J_NOTX  = [[Xs, N0 + wall_t], [0,  1], s0];   // seam A|B, notch wall
J_RIGHT = [[Lt - wall_t, Ys], [-1, 0], s0];   // seam B|C, right wall
J_NOTY  = [[N0 + wall_t, Ys], [ 1, 0], s0b];  // seam B|C, notch wall
JOINTS  = [J_BACK, J_NOTX, J_RIGHT, J_NOTY];

module boss2d() {
    b = boss_width/2; c = 3;
    polygon([[-b, -0.5], [b, -0.5], [b, boss_depth - c], [b - c, boss_depth],
             [-b + c, boss_depth], [-b, boss_depth - c]]);
}

// one block wrapping the notch corner holds both notch-wall sockets
cb_lo = Xs - boss_width/2;
cb_hi = N0 + wall_t + s0b + kh + key_tol + 3.8;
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
fk_lo   = cb_hi;
fk_hi   = Lt - wall_t - boss_depth;
fk_pos  = [for (k = [1:floor_keys_per_seam]) fk_lo + (fk_hi - fk_lo)*k/(floor_keys_per_seam + 1)];
FKEYS   = concat([for (p = fk_pos) [[Xs, p], [0, 1]]],     // seam A|B (u across seam)
                 [for (p = fk_pos) [[p, Ys], [1, 0]]]);    // seam B|C
fk_depth = floor_thickness - 1.0;     // pocket depth, leaves 1 mm of floor above
fk_thick = fk_depth - 0.2;            // key sits 0.2 mm up inside the pocket

module bowtie2d()
    offset(r = 1) offset(delta = -1)
        polygon([[-25, -12], [-4, -6], [4, -6], [25, -12], [25, 12], [4, 6], [-4, 6], [-25, 12]]);

module joint_solids() {
    for (j = [J_BACK, J_RIGHT])
        at_joint(j[0], j[1]) linear_extrude(H) boss2d();
    linear_extrude(H) corner_block2d();
}

module joint_sockets() {
    for (j = JOINTS)
        at_joint(j[0], j[1]) translate([0, j[2], 1]) linear_extrude(H) socket_profile();
    for (p = FKEYS) at_joint(p[0], p[1]) {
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

module interior() {
    difference() {
        union() {
            linear_extrude(floor_thickness) inset2d(wall_t - 0.5);
            lip();
            intersection() {
                joint_solids();
                linear_extrude(H) inset2d(td + 0.2);   // never past the core wall
            }
        }
        joint_sockets();
    }
}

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
module region(name) {
    if (name == "left")   translate([-50, -50, -1]) cube([Xs + 50, BIG, H + 2]);
    if (name == "corner") translate([Xs, Ys, -1])    cube([BIG, BIG, H + 2]);
    if (name == "front")  translate([-50, -50, -1]) cube([BIG, Ys + 50, H + 2]);
}

module piece(name) {
    difference() {
        union() {
            if (name == "left")   skin(u_f3, u_f5);
            if (name == "corner") { skin(u_f2, u_f3); skin(u_f5, u_f6); }
            if (name == "front")  skin(u_f6, u_f2 + P);
            intersection() { interior(); region(name); }
        }
        if (handles && name == "left")  handle_cut(u_h4);
        if (handles && name == "front") handle_cut(u_h1);
    }
}

// flat bow-tie floor key, prints as is
module floor_key() linear_extrude(fk_thick) bowtie2d();

module keys_plate() {
    for (i = [0:3]) translate([i*(2*ku + 6), 0, 0]) key(wall_key_len);
    for (i = [0 : 2*floor_keys_per_seam - 1])
        translate([4*(2*ku + 6) + 26 + (i % 2)*56, (floor(i/2) - (floor_keys_per_seam - 1)/2)*30, 0])
            floor_key();
}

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
        color("BurlyWood")  piece("left");
        color("Tan")        piece("corner");
        color("Wheat")      piece("front");
        color("SaddleBrown") {
            for (j = JOINTS) at_joint(j[0], j[1])
                translate([0, j[2], 1]) linear_extrude(wall_key_len) key_profile();
            for (p = FKEYS) at_joint(p[0], p[1])
                translate([0, 0, 0.2]) linear_extrude(fk_thick) bowtie2d();
        }
    }
    else if (part == "left")       piece("left");
    else if (part == "corner")     piece("corner");
    else if (part == "front")      piece("front");
    else if (part == "keys")       keys_plate();
    else if (part == "wall_key")   key(wall_key_len);
    else if (part == "floor_key")  floor_key();
    else if (part == "joint_test") joint_test();
}

if (part != "none") { if (mirror_L) mirror([1, 0, 0]) place_part(); else place_part(); }

echo(str("Basket outside: ", Lt, " x ", Lt, " mm (arm ", Wa, ")  height ", H,
         " mm   wall path ", P, " mm,  ", NT, " twists/row, ", nrows, " rows, ", NW, " rim wraps"));
echo(str("Piece A (left)   ", Xs, " x ", Wa, " mm"));
echo(str("Piece B (corner) ", Lt - Xs, " x ", Lt - Ys, " mm"));
echo(str("Piece C (front)  ", Wa, " x ", Ys, " mm"));
echo(str("Keys: 4 x wall key ", wall_key_len, " mm, ", 2*floor_keys_per_seam, " x floor bow-tie key 50 x 24 x ", fk_thick, " mm"));
