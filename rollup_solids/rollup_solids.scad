// ============================================================================
//  ROLL-UP CYLINDER & CONE  -  print-in-place nets with hidden hinges
//  One rigid filament (PLA/PETG), no supports, outside face DOWN on the bed.
//
//  Each joint only bends ~20 deg, so the knuckles sit completely BEHIND the
//  outer skin. From outside every joint is one straight line.
//
//  Use a recent OpenSCAD development snapshot with Preferences > Advanced >
//  3D Rendering > Manifold (seconds). The preview in 2021.01 comes up blank.
// ============================================================================

/* [What to show] */
shape = "cylinder";     // [cylinder, cone]
view  = "flat";         // [flat, folded, test]   flat = the one to print, test = 4 slats to try the fit
roll  = 1;              // [0:0.05:1]  folded view: how far the wall is rolled
lid   = 1;              // [0:0.05:1]  folded view: how far the lids are closed

/* [Size, mm] */
cyl_diameter = 60;      // across flats
cyl_height   = 85;
cone_diameter = 80;     // across flats
cone_slant    = 98;

/* [Fit] */
c    = 0.30;            // hinge clearance: 0.35-0.4 if hinges fuse
snap = 0.50;            // lid snap depth: lower = easier to open
seam_fit   = 0.12;      // gap around the dovetail tabs on the closing seam
seam_click = 0.30;      // little bumps that hold the seam: 0 = none

/* [Advanced] */
cyl_sides  = 19;        // odd, so the seam lands opposite the lid hinge
cone_sides = 17;        // 4n+1

is_cone = shape == "cone";
N   = is_cone ? cone_sides : cyl_sides;
m   = (N-1)/2;          // slats are numbered -m .. m ; 0 carries the lid(s)
d   = 360/N;
ra  = (is_cone ? cone_diameter : cyl_diameter)/2;
L   = is_cone ? cone_slant : cyl_height/2;   // slat centre -> ideal end edge
beta = is_cone ? asin(ra/L) : 0;             // wall lean
theta = acos(pow(sin(beta),2) + pow(cos(beta),2)*cos(d));   // bend per joint

// lid hinge
rh  = 2.2;                                   // lid thickness = lid hinge radius
phi = 90 - beta;                             // angle between wall and lid
psi = 180 - phi;                             // lid fold travel
e   = rh/tan(phi/2);

// wall joints
skin = 0.6;
su  = 55;                                    // cone: joints start this far from tip
s2  = L - e - rh - 0.6;
s1  = is_cone ? su : -s2;
ear = 5;
function r(s)  = is_cone ? 1.3 + 0.4*(s-su)/(s2-su) : 1.7;   // knuckle radius
function rc(s) = r(s) - 0.35;                                // pivot cone radius
hc  = skin + 1.7*sqrt(2);                    // cylinder pivot height
// cone: pivot axes all aim at the tip, so the faces meet in a true point
mp  = (skin + 1.3*sqrt(2))/su;
lam = tan(beta - atan(mp))/cos(d/2);
ax  = lam*sin(d/2);  ay = cos(beta) + lam*cos(d/2)*sin(beta);
g   = 2*atan2(ax, ay);                       // cone: flat angle per slat
mj  = mp*cos(g/2);
eps = is_cone ? atan(mj) : 0;
function h(s) = is_cone ? mj*s : hc;
p   = 2*(ra-hc)*tan(d/2);                    // cylinder: flat pitch
T   = is_cone ? 5.5 : hc + 1.7;
sf  = 24;   smin = 8;                        // cone: merge / tip cut-off
$fn = 40;

// ---------- transforms ------------------------------------------------------
function Tr(x,y,z) = [[1,0,0,x],[0,1,0,y],[0,0,1,z],[0,0,0,1]];
function Rx(a) = [[1,0,0,0],[0,cos(a),-sin(a),0],[0,sin(a),cos(a),0],[0,0,0,1]];
function Ry(a) = [[cos(a),0,sin(a),0],[0,1,0,0],[-sin(a),0,cos(a),0],[0,0,0,1]];
function Rz(a) = [[cos(a),-sin(a),0,0],[sin(a),cos(a),0,0],[0,0,1,0],[0,0,0,1]];
Id = Tr(0,0,0);
S  = [[-1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]];
function inv(M) = let(R=[for(i=[0:2])[for(j=[0:2]) M[j][i]]], t=-R*[M[0][3],M[1][3],M[2][3]])
  [[R[0][0],R[0][1],R[0][2],t[0]],[R[1][0],R[1][1],R[1][2],t[1]],[R[2][0],R[2][1],R[2][2],t[2]],[0,0,0,1]];
function J(f) = is_cone
  ? Rz(-g/2)*Rx(eps)*Ry(-f*theta)*Rx(-eps)*Rz(-g/2)
  : Tr(p/2,0,hc)*Ry(-f*theta)*Tr(p/2,0,-hc);
function M(k,f) = k==0 ? Id : k<0 ? S*M(-k,f)*S : M(k-1,f)*J(f);
// lid frame -> wall slat 0 frame, f = 0 flat .. 1 closed
function K(f) = Tr(0,L-e,rh)*Rx(f*psi)*Tr(0,-(L-e),-rh)*Tr(0,L-e+ra-e,0);

// ---------- wall joint (local frame: joint along Y, lower slat on -X) --------
module at(s) translate([0,s,0]) rotate([90,0,0]) linear_extrude(0.001) children();
module loft(a,b) hull(){ at(a) children(0); at(b) children(1); }
module half2(s) polygon([[-60,0],[-c/2,0],[-c/2,h(s)],
                         [-(T+2-h(s))*tan(theta/2)-c/2,T+2],[-60,T+2]]);
module halfA(a,b) loft(a,b){ half2(a); half2(b); }
module drop2(s,o,own=0) { if (own!=0) let(z=h(s)-r(s)*sqrt(2))      // root on own slat
                      polygon([[0,z],[-own*c/2,z-c/2],[-own*(c/2+0.3),z-c/2],[0,h(s)]]);
                     translate([0,h(s)]) circle(r(s)+o);
                    polygon([[0,h(s)-(r(s)+o)*sqrt(2)],
                             [(r(s)+o)/sqrt(2),h(s)-(r(s)+o)/sqrt(2)],[0,h(s)],
                             [-(r(s)+o)/sqrt(2),h(s)-(r(s)+o)/sqrt(2)]]); }
module drop(a,b,o=0,own=0) loft(a,b){ drop2(a,o,own); drop2(b,o,own); }
module pin(s,dir,rad,ht) translate([0,s,h(s)])
  rotate([dir>0 ? eps-90 : eps+90,0,0]) { translate([0,0,-0.02]) cylinder(r1=rad,r2=max(0.1,rad-ht),h=ht);
    translate([0,0,-0.15]) cylinder(r=rad,h=0.14); }   // (clears the tilted mouth)
// closing seam: dovetail tabs behind the skin, pressed together from outside
tz = 0.9;  tl = 2.8;  tw = 6;
tabs = is_cone ? [64,75,85] : [-27,-9,9,27]*(L/42.5);
module tab_plan(o) offset(delta=o) polygon([[-0.5,-tw/2],[0,-tw/2],[tl,-tw/2-1.1],[tl,tw/2+1.1],[0,tw/2],[-0.5,tw/2]]);
module tabs(o=0,top=T) for(s=tabs) {
  intersection() {
    translate([0,s,0]) linear_extrude(top) tab_plan(o);
    rotate([90,0,0]) linear_extrude(400,center=true)
      polygon([[-3,tz-c/2-o*1.4],[-c/2,tz-c/2-o*1.4],[tl+1,tz+tl+1-o*1.4],[tl+1,top+1],[-3,top+1]]);
  }
  if (seam_click>0) for(q=[-1,1]) translate([1.5,s+q*(tw/2+0.6),T-1.2]) hull() {
    sphere(r=seam_click+o*1.5,$fn=12); translate([-0.0,-q*0.5,0]) sphere(r=seam_click+o*1.5,$fn=12);
    if (o>0) translate([0,-q*0.5,0.3]) sphere(r=0.2); }
}
module closed_joint() multmatrix(is_cone ? Rx(eps)*Ry(theta)*Rx(-eps)
                                         : Tr(0,0,hc)*Ry(theta)*Tr(0,0,-hc)) children();

module frameR() multmatrix(is_cone ? Rz(-g/2) : Tr( p/2,0,0)) children();
module frameL() multmatrix(is_cone ? Rz( g/2) : Tr(-p/2,0,0)) children();

// ---------- lid profile helpers (q = distance from lid axis, t = up) ---------
function qo(t) = ra - t*tan(beta);                     // wall outside
function qi(t) = qo(t) - T/cos(beta);                  // wall inside
function qp(t) = qi(t) - 0.25;                         // lid plug outside
function qr(t) = ra - e + sqrt(max(0,rh*rh-pow(rh-t,2)));   // rolled lid edge
c0 = 0.25;  tg = 1.2;  inset = 0.8;  hp = 3.8;  tb = rh + 2.3;
qs = qo(rh) - inset;
module prism(w) rotate([90,0,90]) linear_extrude(w,center=true) scale([-1,1]) children();
module ngon(a1,a2,ht) rotate(-90-d/2) cylinder(r1=a1/cos(d/2),r2=a2/cos(d/2),h=ht,$fn=N);
module sector(a) rotate(0) linear_extrude(40,center=true)
  polygon([[0,0],[-200*tan(a/2),-200],[200*tan(a/2),-200]]);
locked = [for(k=[-m:m]) if (abs(k)>=3) k];             // slats held by the lid groove

// ---------- lid (own frame: centre at origin, outside face on z=0) ----------
hb = 1.75;                                   // half width of lid's centre knuckle
xe = 3.9;                                    // outer side of the wall's two knuckles
module lid_knuckle(x0,x1,o=0) translate([x0,-(ra-e),rh]) rotate([0,90,0]) cylinder(r=rh+o,h=x1-x0);
module lid_part() {
  st = [for(i=[0:10]) rh*(1-cos(i*9))];
  difference() {
    union() {
      difference() {
        for(i=[0:9]) translate([0,0,st[i]]) ngon(qr(st[i]),qr(st[i+1]),st[i+1]-st[i]+0.001);
        for(s=[-1,1]) lid_knuckle(s>0 ? hb : -xe-c, s>0 ? xe+c : -hb, c);
      }
      lid_knuckle(-hb,hb);
      intersection() {                                         // plug, open at hinge
        difference() {
          translate([0,0,rh-tg]) union() {
            ngon(qp(rh-tg),qp(rh+hp-0.8),tg+hp-0.8);
            translate([0,0,tg+hp-0.81]) ngon(qp(rh+hp-0.8),qp(rh+hp)-0.8,0.8);
          }
          translate([0,0,-1]) ngon(qp(rh)-2.4,qp(rh+hp)-2.6,rh+hp+2);
        }
        union() for(k=locked) rotate(k*d) sector(d*1.02);
      }
      for(k=[-m+1,-m+4,m-4,m-1]) rotate(k*d) prism(4.5)        // snap ridges
        polygon([[qp(tb)-0.5,tb+1.1],[qp(tb)-0.5,tb-0.5],[qi(tb)+snap,tb],[qi(tb)+snap,tb+0.15]]);
    }
    difference() {                                             // groove for wall ends
      for(k=locked) intersection() {
        rotate(k*d) prism(40) polygon([[qp(rh-tg-0.2),rh-tg-0.2],[qs-tg,rh-tg-0.2],
                     [qs+0.2,rh],[qs+0.2,rh+1],[qp(rh+1),rh+1]]);
        rotate(k*d) sector(d*1.001);
      }
      for(s=[-1,1]) rotate(s*(m-0.5)*d) translate([-0.5,-ra,0]) cube([1,20,rh]);  // seam keepers
    }
    for(s=[-1,1]) translate([s*hb,-(ra-e),rh]) rotate([0,-90*s,0])
      translate([0,0,-0.01]) cylinder(r1=1.28,r2=0.1,h=1.18);
    translate([0,ra-0.1,rh+0.4]) rotate([0,90,0]) cylinder(r=1.1,h=14,center=true);  // nail slot
  }
}
// what the lid removes from a wall slat (lid frame, closed)
module end_cut(lock) difference() {
  union() {
    prism(60) polygon([[ra-25,-25],[ra+25,-25],[ra+25,rh+c0],[ra-25,rh+c0]]);
    if (lock) prism(60) polygon([[qi(tb)-2,tb-0.75],[qi(tb)+snap+0.25,tb-0.25],
                                 [qi(tb)+snap+0.25,tb+0.4],[qi(tb)-2,tb+3.2]]);
  }
  if (lock) difference() {
    prism(60) polygon([[ra-24,rh+c0+0.1],[ra-24,rh-tg],[qs-tg,rh-tg],[qs,rh],[qs,rh+c0+0.1]]);
    for(s=[-1,1]) rotate(s*d/2) translate([-0.8,-ra-5,-5]) cube([1.6,25,rh+5]);
  }
}
// room for the rolled lid edge to swing (slat 0 frame)
module swing() translate([0,L-e,rh]) { x1 = (ra)*tan(d/2);
  rotate([0,90,0]) cylinder(r=rh+c,h=2*x1,center=true);
  for(s=[-1,1]) translate([s*x1,0,0]) rotate([0,90*s,0]) cylinder(r1=rh+c,r2=c,h=rh/tan(d)); }

// ---------- wall slat (own frame) -------------------------------------------
module mitre2() {   // cone: plane where two merged tips meet
  w = [sin(d), sin(beta)*cos(d), -cos(beta)*cos(d)];
  n = [cos(d),-sin(beta)*sin(d), cos(beta)*sin(d)];
  a = [0,cos(beta),sin(beta)];
  multmatrix([[n[0],a[0],w[0],0],[n[1],a[1],w[1],0],[n[2],a[2],w[2],0],[0,0,0,1]])
    translate([-100.12,-10,-100]) cube([100,200,200]);
}
module slab(a,b) { if (is_cone) difference() {
    cylinder(r=b,h=T,$fn=180); translate([0,0,-1]) cylinder(r=a,h=T+2,$fn=180); }
  else translate([-50,-L-5,0]) cube([100,2*L+10,T]); }

module slat(k) {
  even = k%2==0;
  first = k==-m;  last = k==m;
  a0 = is_cone ? 0 : -L-5;   b0 = L+5;
  difference() {
    union() {
      difference() {
        union() {
          intersection() {                                     // body
            slab(is_cone ? (even ? smin : sf+0.4) : 0, L+5);
            frameR() halfA(a0,b0);
            frameL() mirror([1,0,0]) halfA(a0,b0);
          }
          if (is_cone && even) intersection() {                // merged tip
            slab(smin,sf);
            if (last) frameR() halfA(a0,b0);
            else intersection() { rotate(-g) translate([-100-c/2,-1,0]) cube([100,200,T]); mitre2(); }
            if (first) frameL() mirror([1,0,0]) halfA(a0,b0);
            else intersection() { rotate(g) translate([c/2,-1,0]) cube([100,200,T]); mirror([1,0,0]) mitre2(); }
          }
        }
        if (!last) frameR() { drop(s1-c,s1+ear+c,c); drop(s2-ear-c,s2+c,c); }
        if (first) frameL() closed_joint() tabs(seam_fit,30);
        else frameL() drop(s1+ear,s2-ear,c);
      }
      if (last) frameR() tabs();
      else frameR() drop(s1+ear+c,s2-ear-c,0,1);
      if (!first) frameL() { drop(s1,s1+ear,0,-1); drop(s2-ear,s2,0,-1);
        pin(s1+ear,1,rc(s1+ear),rc(s1+ear)-0.1); pin(s2-ear,-1,rc(s2-ear),rc(s2-ear)-0.1); }
    }
    if (!last) frameR() {                                      // pivot sockets
      pin(s1+ear+c, 1, rc(s1+ear)-c+0.33, rc(s1+ear)-c+0.23);
      pin(s2-ear-c,-1, rc(s2-ear)-c+0.33, rc(s2-ear)-c+0.23); }
    for(end = is_cone ? [0] : [0,1]) mirror([0,end,0]) {
      multmatrix(K(1)) end_cut(abs(k)>=3);
      if (abs(k)<=2) for(f=[0,0.2,0.4,0.6,0.8,1]) multmatrix(inv(M(k,f))) swing();
    }
    translate([-100,-200,T]) cube([200,400,20]);
  }
  if (k==0) for(end = is_cone ? [0] : [0,1]) mirror([0,end,0]) for(s=[-1,1]) {  // lid knuckles
    translate([s*(hb+c),L-e,rh]) rotate([0,90*s,0]) {
      cylinder(r=rh,h=xe-hb-c);
      rotate([180,0,0]) translate([0,0,-0.01]) cylinder(r1=1.3,r2=0.1,h=1.2); }
    intersection() {
      translate([s>0 ? hb+c : -xe, L-e-rh-0.25, 0]) cube([xe-hb-c, rh+0.25, T]);
      union() { translate([-20,L-e-rh-0.25,0]) cube([40,rh+0.25,rh]);
        difference(){ translate([-20,0,0]) cube([40,L-e,T]); multmatrix(K(1)) end_cut(false);} }
    }
  }
}

// ---------- layout ----------------------------------------------------------
only = undef;   // render one part: a slat number, or "lid"
module assembly(f,l) {
  for(k=[-m:m]) color(abs(k)%2==0 ? "#8fd3f0" : "#7cc8ea") multmatrix(M(k,f)) slat(k);
  for(end = is_cone ? [0] : [0,1]) color("#5fb4dc") multmatrix(Rz(180*end)*K(l)) lid_part();
}
if (only == "lid") lid_part();
else if (only != undef) slat(only);
else if (view == "flat") assembly(0,0);
else if (view == "test") {          // two hinged pairs: try the hinge, then press the pairs together
  for(k=[m-1,m])  multmatrix(inv(M(m,0))*M(k,0)) slat(k);
  for(k=[-m,-m+1]) multmatrix(Tr(is_cone ? 30 : 16,0,0)*inv(M(-m,0))*M(k,0)) slat(k);
}
else assembly(roll,lid);
echo(N=N, bend=theta, lid_fold=psi, pitch=p, flat_angle=g, T=T);
