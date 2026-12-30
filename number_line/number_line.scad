// Hopping number line, 0-50 (modular, snap-over puzzle joints)
//
// A peg-mounted character slides along the green channel, hops over the bump
// between two numbers and drops into the hole of the next one.
//
// Board 0 carries 0-10, every later board carries ten more numbers.
// Everything prints flat without supports. All colours of one board share the
// same origin, so load them into the slicer together as one multi-part object.

/* [What to show] */
view   = "assembly"; // [assembly, joined, board, token, peg]
board  = 0;          // [0:1:9]
token  = "frog";     // [frog, car, bunny, ladybug, apple]
// Export a single filament colour, or all of them
colour = "all";      // [all, white, green, black, red]

/* [Number line] */
max_number = 50;     // [10:10:100]
pitch      = 18;     // distance between numbers

/* [Board] */
board_h    = 50;
board_t    = 7;
chan_depth = 3;      // channel depth below the top face
floor_t    = 1.2;    // thickness of the green channel floor
raise      = 1.0;    // how far numbers and line stand proud
inlay      = 0.6;    // how far numbers and line are sunk in
// Gap around the coloured inlays: 0 for multi-colour printing,
// about 0.15 to print the pieces separately and glue them in
inlay_gap  = 0;

/* [Fit] */
hole_d     = 6.4;
peg_d      = 5.6;
joint_gap  = 0.2;    // play around the puzzle knobs
seam_gap   = 0.1;    // each joined end is shortened by this

/* [Hidden] */
$fn = 48;
eps = 0.01;

hole_y  = 33;
line_y  = hole_y - 8.5;
num_y   = 11.7;
bump_r  = (pitch - hole_d) / 2;
peak    = 12.8;      // channel top above hole centre, between numbers
cusp    = 9.6;       // channel top above hole centre, at a number
floor_z = board_t - chan_depth;

knob_ys   = [8, 21.5];
knob_r    = 3.8;
knob_neck = 4.4;
knob_x    = 5;       // knob centre beyond the board edge
knob_t    = 4;

token_t = 3;
peg_len = board_t - 0.5;
tenon_d = 4;
tenon_h = 1.6;

n_boards = max_number / 10;
tokens   = ["frog", "car", "bunny", "ladybug", "apple"];
colours  = ["white", "green", "red", "black"];

// ---------- helpers ----------
function rgb(c) = c == "green" ? [0.55, 0.85, 0.12]
                : c == "red"   ? [0.80, 0.10, 0.10]
                : c == "black" ? [0.10, 0.10, 0.10] : [0.96, 0.96, 0.96];

module tint(c) if (colour == "all" || colour == c) color(rgb(c)) children();

function arc(cx, cy, rx, ry, a0, a1, n = 24) =
    [for (i = [0:n]) let (a = a0 + (a1 - a0) * i / n)
        [cx + rx * cos(a), cy + ry * sin(a)]];

module stroke(pts, w) for (i = [0:len(pts) - 2]) hull() {
    translate(pts[i])     circle(d = w, $fn = 20);
    translate(pts[i + 1]) circle(d = w, $fn = 20);
}

module ellipse(rx, ry) scale([rx, ry]) circle(1);

// ---------- numerals: rounded strokes, centrelines in a 5.2 x 11 box ----------
six = [concat([[3.7, 11]], arc(2.6, 3.1, 2.6, 3.1, 155, 515, 40))];
function glyph(d) =
    d == 0 ? [concat(arc(2.6, 8.4, 2.6, 2.6, 180, 0), arc(2.6, 2.6, 2.6, 2.6, 0, -180), [[0, 8.4]])] :
    d == 1 ? [[[0, 9], [2, 11], [2, 0]]] :
    d == 2 ? [concat(arc(2.6, 8.3, 2.6, 2.7, 165, -35), [[0, 0], [5.2, 0]])] :
    d == 3 ? [concat(arc(2.5, 8.5, 2.4, 2.5, 150, -90), arc(2.5, 3, 2.7, 3, 90, -150))] :
    d == 4 ? [[[3.3, 11], [0, 3], [5.2, 3]], [[3.8, 5.6], [3.8, 0]]] :
    d == 5 ? [concat([[4.8, 11], [0.7, 11], [0.4, 6]], arc(2.4, 3.5, 2.8, 3.5, 128, -145))] :
    d == 6 ? six :
    d == 7 ? [[[0, 11], [5.2, 11], [1.6, 0]], [[1.5, 5.4], [5, 5.4]]] :
    d == 8 ? [arc(2.6, 8.4, 2.25, 2.6, 0, 360, 40), arc(2.6, 2.9, 2.6, 2.9, 0, 360, 40)] :
             [[for (p = six[0]) [5.2 - p[0], 11 - p[1]]]];
function glyph_w(d) = d == 1 ? 2 : 5.2;

function digits(n) = n < 10 ? [n] : concat(digits(floor(n / 10)), [n % 10]);
function offs(ds, i, gap) = i == 0 ? 0 : offs(ds, i - 1, gap) + glyph_w(ds[i - 1]) + gap;

// centred on the origin; tens are taller and bolder
module number2d(n) {
    ds  = digits(n);
    big = n % 10 == 0;
    w   = big ? 2.3 : 2;
    sy  = big ? 1.15 : 1;
    sx  = len(ds) > 2 ? 0.68 : big ? 0.94 : 1;
    gap = w / sx + 0.9;
    tot = offs(ds, len(ds) - 1, gap) + glyph_w(ds[len(ds) - 1]);
    for (i = [0:len(ds) - 1]) for (g = glyph(ds[i]))
        stroke([for (p = g) [(p[0] + offs(ds, i, gap) - tot / 2) * sx, (p[1] - 5.5) * sy]], w);
}
function number_colour(n) = n % 10 == 0 ? "red" : n % 5 == 0 ? "green" : "black";

// ---------- board layout (x = 0 is the left edge) ----------
function first_n(b) = b == 0 ? 0 : 10 * b + 1;
function last_n(b)  = 10 * b + 10;
function count(b)   = last_n(b) - first_n(b) + 1;
function len_x(b)   = count(b) * pitch;
function num_x(b, n) = (n - first_n(b) + 0.5) * pitch;
function is_last(b) = b == n_boards - 1;

// Channel top edge for the hop centred on x = 0
module hop_arch() {
    r = (pow(pitch / 2, 2) + pow(peak - cusp, 2)) / (2 * (peak - cusp));
    intersection() {
        translate([0, peak - r]) circle(r, $fn = 160);
        translate([-pitch / 2 - eps, 0]) square([pitch + 2 * eps, peak + 1]);
    }
}
// Half hop that closes the channel at the very start / end of the line
module end_arch() {
    hx = pitch / 2 + hole_d / 2;
    y0 = 2;
    cy = (hx * hx + y0 * y0 - peak * peak) / (2 * (y0 - peak));
    intersection() {
        translate([0, cy]) circle(peak - cy, $fn = 160);
        translate([-hx, 0]) square([hx + eps, peak + 1]);
    }
}

module channel2d(b) translate([0, hole_y]) {
    difference() {
        union() for (n = [first_n(b) - 1 : last_n(b)]) translate([num_x(b, n) + pitch / 2, 0]) {
            if (n == 0) {
                end_arch();
                intersection() { hop_arch(); translate([0, 0]) square(pitch); }
            } else if (n == max_number - 1) {
                mirror([1, 0]) end_arch();
                intersection() { hop_arch(); translate([-pitch, 0]) square(pitch); }
            } else if (n > 0 && n < max_number) hop_arch();
        }
        for (n = [first_n(b) - 1 : last_n(b)])
            translate([num_x(b, n) + pitch / 2, 0]) circle(bump_r);
    }
    holes2d(b);
}
module holes2d(b) for (n = [first_n(b):last_n(b)]) translate([num_x(b, n), 0]) circle(d = hole_d);

module axis2d(b) {
    x0 = b == 0 ? num_x(b, 0) - 1 : seam_gap;
    x1 = is_last(b) ? num_x(b, last_n(b)) + 1 : len_x(b) - seam_gap;
    translate([x0, line_y - 0.8]) square([x1 - x0, 1.6]);
    for (n = [first_n(b):last_n(b)])
        stroke([[num_x(b, n), line_y - 2.2], [num_x(b, n), line_y + 2.2]], 1.8);
}

module marks2d(b, c) {
    if (c == "black") axis2d(b);
    for (n = [first_n(b):last_n(b)]) if (number_colour(n) == c)
        translate([num_x(b, n), num_y]) number2d(n);
}

module outline2d(b) {
    x0 = b == 0 ? 0 : seam_gap;
    x1 = len_x(b) - (is_last(b) ? 0 : seam_gap);
    r0 = b == 0 ? 2.5 : 0.8;
    r1 = is_last(b) ? 2.5 : 0.8;
    hull() for (y = [0, 1]) {
        translate([x0 + r0, y ? board_h - r0 : r0]) circle(r0);
        translate([x1 - r1, y ? board_h - r1 : r1]) circle(r1);
    }
}

// Knob pointing left from x = 0; g grows it into a socket
module knob2d(g = 0) {
    translate([-knob_x, 0]) circle(knob_r + g);
    translate([-knob_x, -knob_neck / 2 - g]) square([knob_x + 1, knob_neck + 2 * g]);
}
module knob() {
    c = 0.5;
    translate([0, 0, c]) linear_extrude(knob_t - 2 * c, convexity = 10) knob2d();
    linear_extrude(knob_t, convexity = 10) knob2d(-c);
}

module board_white(b) difference() {
    union() {
        linear_extrude(board_t - 0.6, convexity = 10) outline2d(b);
        hull() {
            translate([0, 0, board_t - 0.7]) linear_extrude(0.1, convexity = 10) outline2d(b);
            linear_extrude(board_t, convexity = 10) offset(delta = -0.6) outline2d(b);
        }
        if (b > 0) for (y = knob_ys) translate([seam_gap, y, 0]) knob();
    }
    translate([0, 0, floor_z - floor_t]) linear_extrude(board_t, convexity = 10) offset(delta = inlay_gap) channel2d(b);
    translate([0, hole_y, -1]) linear_extrude(board_t, convexity = 10) holes2d(b);
    translate([0, 0, board_t - inlay]) linear_extrude(5, convexity = 10) offset(delta = inlay_gap)
        for (c = colours) marks2d(b, c);
    // sockets open downwards only, so the face stays clean
    if (!is_last(b)) for (y = knob_ys) translate([len_x(b), y, -1])
        linear_extrude(1 + knob_t + 0.4, convexity = 10) knob2d(joint_gap);
}

module board_part(b) {
    tint("white") board_white(b);
    tint("green") translate([0, 0, floor_z - floor_t]) linear_extrude(floor_t, convexity = 10)
        intersection() {
            difference() { channel2d(b); translate([0, hole_y]) holes2d(b); }
            outline2d(b);
        }
    for (c = colours) tint(c)
        translate([0, 0, board_t - inlay]) linear_extrude(inlay + raise, convexity = 10) marks2d(b, c);
}

// ---------- characters ----------
// The peg is at the origin. Nothing may reach below y = -5.2 (tick marks).
// body2d = full-thickness shape, face2d = raised detail. Where colours
// overlap, black wins over red, red over green, green over white.
module mirrored() { children(); mirror([1, 0]) children(); }

module bug_pose() translate([0, 0.9]) rotate(-42) children();

module body2d(t, c) {
    if (t == "frog" && c == "green") {
        translate([0, 0.8]) ellipse(7.4, 5.9);
        mirrored() translate([4, 6.4]) circle(3.4);
    }
    if (t == "car" && c == "red") {
        offset(1) offset(-1) {
            hull() mirrored() { translate([6.4, -2]) circle(1.4); translate([6, 1.6]) circle(1.8); }
            hull() mirrored() { translate([4.8, 2]) circle(1); translate([3.2, 7.2]) circle(1.2); }
        }
    }
    if (t == "car" && c == "black") mirrored() translate([4.2, -2.7]) circle(2.5);
    if (t == "bunny" && c == "white") {
        translate([0, 0.5]) ellipse(6.4, 5.7);
        mirrored() translate([2.8, 8]) rotate(-8) ellipse(2.1, 5.6);
    }
    if (t == "ladybug") bug_pose() {
        if (c == "red") circle(6);
        if (c == "black") {
            difference() { translate([0, 6.2]) circle(3.2); circle(6); }
            mirrored() {
                stroke([[1.2, 8.4], [2.6, 11]], 1.4);
                translate([2.6, 11]) circle(1.2);
            }
        }
    }
    if (t == "apple") {
        if (c == "red") offset(-0.6) offset(0.6) {
            mirrored() hull() { translate([2.9, 2.5]) circle(4.1); translate([2.3, -0.2]) circle(4); translate([1.5, -2.9]) circle(2.2); }
        }
        if (c == "black") stroke([[0, 5.4], [0.2, 7.5], [0.9, 9.6]], 1.5);
        if (c == "green") translate([0.8, 7.6]) rotate(25) intersection() {
            translate([2.8, -2]) circle(3.6);
            translate([2.8, 2]) circle(3.6);
        }
    }
}

module face2d(t, c) {
    if (t == "frog") {
        if (c == "white") mirrored() translate([4, 6.6]) circle(2.5);
        if (c == "black") {
            mirrored() translate([3.8, 6.6]) circle(1.3);
            stroke(arc(0, 1.6, 4.6, 3.6, 200, 340), 1.1);
        }
        if (c == "red") mirrored() translate([4.8, 0.6]) circle(1.1);
    }
    if (t == "car") {
        if (c == "white") {
            offset(0.4) mirrored() polygon([[1, 3.4], [3.9, 3.4], [2.9, 6.6], [1, 6.6]]);
            mirrored() translate([4.2, -2.7]) circle(1.1);
        }
        if (c == "black") mirrored() translate([4.2, -2.7]) difference() { circle(2.5); circle(1.1); }
    }
    if (t == "bunny") {
        if (c == "red") mirrored() translate([2.8, 8.6]) rotate(-8) ellipse(1, 3.7);
        if (c == "black") {
            mirrored() translate([2.5, 1.7]) circle(0.95);
            translate([0, -0.4]) ellipse(1.1, 0.8);
            mirrored() stroke(concat([[0, -0.6], [0, -1.8]], arc(1, -1.8, 1, 1, 180, 340, 10)), 0.9);
        }
    }
    if (t == "ladybug") bug_pose() {
        if (c == "black") {
            stroke([[0, -5.3], [0, 5]], 1);
            mirrored() for (p = [[2.3, 2.9], [3.9, 0], [2.2, -2.9]]) translate(p) circle(0.95);
        }
        if (c == "white") mirrored() translate([1.3, 7.5]) circle(0.7);
    }
    if (t == "apple" && c == "white") translate([-3.6, 3.6]) rotate(-25) ellipse(1, 1.6);
}

// Colours later in the list win
module winner(ci) difference() {
    children(0);
    if (ci < len(colours) - 1) children(1);
}

// Colours that have a full-thickness body; skipping the others avoids empty
// differences, which hide neighbouring parts in the F5 preview
function body_colours(t) = t == "frog" ? ["green"] : t == "car" ? ["red", "black"]
    : t == "bunny" ? ["white"] : t == "ladybug" ? ["red", "black"] : ["red", "green", "black"];

module token_part(t) for (ci = [0:len(colours) - 1]) tint(colours[ci]) {
    if (len([for (c = body_colours(t)) if (c == colours[ci]) 1]) > 0) difference() {
        linear_extrude(token_t, convexity = 10) winner(ci) {
            body2d(t, colours[ci]);
            for (j = [ci + 1 : 1 : len(colours) - 1]) body2d(t, colours[j]);
        }
        translate([0, 0, token_t - inlay]) linear_extrude(5, convexity = 10) offset(delta = inlay_gap)
            for (c = colours) face2d(t, c);
        translate([0, 0, -1]) cylinder(d = tenon_d + 0.2, h = 1 + tenon_h + 0.2);
    }
    translate([0, 0, token_t - inlay]) linear_extrude(inlay + 0.8, convexity = 10) winner(ci) {
        face2d(t, colours[ci]);
        for (j = [ci + 1 : 1 : len(colours) - 1]) face2d(t, colours[j]);
    }
}

// Prints standing on its wide end; the thin tenon is glued into the token
module peg() {
    c = 0.6;
    cylinder(d1 = peg_d - 2 * c, d2 = peg_d, h = c);
    translate([0, 0, c]) cylinder(d = peg_d, h = peg_len - c);
    cylinder(d = tenon_d, h = peg_len + tenon_h);
}

module token_on(b, n, t) translate([num_x(b, n), hole_y, board_t]) {
    token_part(t);
    translate([0, 0, -peg_len]) tint("white") peg();
}

// ---------- output ----------
spots = [4, 18, 23, 36, 47];

module show(joined) for (b = [0:n_boards - 1])
    translate(joined ? [first_n(b) * pitch, 0, 0] : [b == 0 ? 0 : pitch, -b * (board_h + 18), 0]) {
        board_part(b);
        if (b < len(tokens)) token_on(b, spots[b], tokens[b]);
    }

if (view == "assembly") show(false);
if (view == "joined")   show(true);
if (view == "board")    board_part(board);
if (view == "token")    token_part(token);
if (view == "peg")      peg();
