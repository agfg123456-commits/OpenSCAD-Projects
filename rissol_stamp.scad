// =====================================================================
//  Word stamps for the rissol presses (rissol_press.scad)
//  A thin insert that sits in the bowl of the half lying on the table and
//  presses a word into the dough. The presses themselves are not changed:
//  this file only reads their shape, so the underside matches the bowl.
//
//  A small lip along the straight side drops into the gap at the hinge and
//  stops the stamp sliding. Fits either half. Letters are mirrored so the
//  word reads the right way on the rissol, fold at the bottom.
//
//  Prints standing up on its straight side, no supports.
// =====================================================================
include <rissol_press.scad>

word       = "CAMARÃO";   // CAMARÃO, LEITÃO, CARNE, FRANGO, or your own
shape      = "round";     // [round, square]  must match the press
size       = "medium";    // [small, medium, leitao, custom]
letter_h   = 1.6;         // how far the letters stand up
plate_t    = 1.6;         // plate thickness under the letters
rim_t      = 1.0;         // thinner border, so it leaves less of a line
fit_gap    = 0.15;        // space between stamp and bowl
lip_t      = 0.6;         // lip thickness (the hinge gap is 1 mm)
lip_h      = 1.8;         // lip depth (the bowl floor is 2.4 mm there)
font       = "Liberation Sans:style=Bold";
as_printed = true;        // false = sitting in the bowl, for checking

/* [Hidden] */
y0   = -0.2;              // outer face of the lip; the press starts at y = 0.5
part = "cutter";          // the press file then draws cutter(), replaced here
module cutter() if (as_printed) translate([0, 0, 0.2]) rotate([90, 0, 0]) stamp();
                else stamp();

assert(lip_t + y0 < 0.45, "lip too thick for the hinge gap");

// [width / letter height, height with accents / letter height] for this font
function shape_of(w) = w == "CAMARÃO" ? [7.59, 1.29] : w == "LEITÃO" ? [5.33, 1.29]
                     : w == "CARNE"   ? [5.17, 1.01] : w == "FRANGO" ? [6.30, 1.01]
                     : [1.05*len(w), 1.01];
asp    = shape_of(word);
w_max  = (sq ? 1.5  : 1.2) * rp;
h_max  = (sq ? 0.42 : 0.3) * rp;
word_w = min(w_max, asp[0]*h_max);
cap    = min(h_max, 1.45*word_w/asp[0]);       // up to 45% taller, to read better
word_y = (sq ? 0.42*(len_y - band) : 0.36*rp) - cap/2;
echo(str("STAMP ", word, " ", shape, " ", size, ": word ", word_w, " wide, letters ", cap, " tall"));

module word_2d() translate([0, word_y]) mirror([1, 0])
    resize([word_w, cap*asp[1]]) text(word, size = 10, font = font, halign = "center", $fn = 24);

// outline of the bowl shrunk to k
module zone(k) intersection() {
    if (sq) offset(r = 12) square([2*k*rp - 24, 2*k*(len_y - band) - 24], center = true);
    else circle(r = k*rp, $fn = 180);
    translate([-200, y0 - 1]) square([400, 300]);
}

// slice of space between two copies of the bowl surface, inside a 2D outline
module layer(z0, z1) intersection() {
    difference() {
        translate([0, 0, z1]) if (sq) body_sq(false); else body(false);
        translate([0, 0, z0]) if (sq) body_sq(false); else body(false);
    }
    linear_extrude(60) children();
}

module stamp() {
    layer(fit_gap, fit_gap + rim_t) zone(0.88);
    layer(fit_gap, fit_gap + plate_t) zone(0.82);
    layer(fit_gap + plate_t - 0.3, fit_gap + plate_t + letter_h) intersection() { word_2d(); zone(0.82); }
    layer(fit_gap - lip_h, fit_gap + 0.3) intersection() {
        zone(0.82);
        translate([-200, y0]) square([400, lip_t]);
    }
}
