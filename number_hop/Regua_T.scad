// Number Hop v3: hidden lower-layer connectors. Original two-level T-track; millimeters.
// OpenSCAD 2021+. Separately printable lower and upper layer also provided.
start_value=0; count=11; step_value=1;
join_left=false;join_right=true;
part="top"; // cap, gauge_pin, gauge_holes, top, bottom, topwhite, topblack, topred, toplime, bottomwhite, bottomgreen
pitch=18.5; width=64; thickness=7.8;
track_y=39; amplitude=8.8;
throat_d=6.5; well_d=8.6; chamber_d=10.6;
floor_z=1.7; split_z=4.2;
clearance=.30;
// Alignment dowels: round pins on the bottom press into hexagonal holes in the
// top. Six flats grip the pin and the corners leave room for glue if needed.
dowel_d=5.0;       // pin diameter
dowel_af=4.9;      // hole across flats: smaller = tighter; 4.9 chosen with the printed gauge
dowel_h=2.0; dowel_hole_h=2.4;   // 0.4 left at the tip so the layers close fully
tab_gap=.2;        // joint tabs sit this far below the lid
cap_len=10;        // removable end piece
font="Nunito:style=Bold";
$fn=40; L=count*pitch;
function frac(x)=((x-pitch/2)/pitch-floor((x-pitch/2)/pitch));
function cy(x)=track_y+amplitude*sqrt(max(0,1-pow(2*frac(x)-1,2)));
a=join_left?-2:pitch/2;
b=join_right?L+2:L-pitch/2;
module roundtab(){
 union(){translate([-.65,-2.7])square([4.2,5.4]);translate([3.6,0])circle(r=4.2);}
}
module body2(joints=true){
 difference(){
  union(){
   hull(){for(x=[2,L-2],y=[2,width-2])translate([x,y])circle(r=2);}
   if(joints&&join_left)for(y=[9.5,29.5])translate([0,y])mirror([1,0,0])roundtab();
  }
  if(joints&&join_right)for(y=[9.5,29.5])translate([L,y])mirror([1,0,0])offset(delta=clearance)roundtab();
 }
}
module path2(d){
 union(){
  for(j=[-1:count-1],k=[0:15]){
   x1=max(a,min(b,(j+.5)*pitch+pitch*k/16));x2=max(a,min(b,(j+.5)*pitch+pitch*(k+1)/16));
   hull(){translate([x1,cy(x1)])circle(d=d,$fn=24);translate([x2,cy(x2)])circle(d=d,$fn=24);}
  }
 }
}
module cavity2(d){
 union(){path2(d);for(i=[0:count-1])translate([(i+.5)*pitch,track_y])circle(d=well_d);}
}
module section(d,z,h,joints=true){
 translate([0,0,z]) linear_extrude(h)difference(){body2(joints);if(d>0)cavity2(d);}
}
// Pins avoid the track, the joint sockets and the board edges
function dowels()=let(m=floor(count/2)*pitch)concat(
 [for(i=[0,round((count-1)/3),round((count-1)*2/3),count-1])[(i+.5)*pitch,57.5]],
 [for(x=[pitch,m,L-pitch],y=[6.5,33])[x,y]]);
module pin(){
 cylinder(d=dowel_d,h=dowel_h-.4,$fn=72);
 translate([0,0,dowel_h-.4])cylinder(d1=dowel_d,d2=dowel_d-.8,h=.4,$fn=72);
}
module pinhole(af=dowel_af){
 k=1/cos(30);
 translate([0,0,-.1])cylinder(d=af*k,h=dowel_hole_h+.1,$fn=6);
 // Lead-in, also absorbs the squashed first layer
 translate([0,0,-.01])cylinder(d1=(af+.8)*k,d2=af*k,h=.4,$fn=6);
}
module pins(){for(p=dowels())translate([p[0],p[1],split_z])pin();}
module tabtrim(){difference(){children();if(join_left)translate([-20,0,split_z-tab_gap])cube([20,width,5]);}}
// One-piece end: covers the sockets and closes the track. Lift off to extend.
module cap(){
 linear_extrude(thickness)hull()for(x=[2,cap_len-2],y=[2,width-2])translate([x,y])circle(r=2);
 linear_extrude(split_z-tab_gap)for(y=[9.5,29.5])translate([0,y])mirror([1,0,0])roundtab();
}
gauge=[4.9,5.0,5.1,5.2,5.3];
module gauge_pin(){linear_extrude(split_z)rrect(12,24);translate([0,6,split_z])pin();}
module gauge_holes(){
 difference(){linear_extrude(thickness-split_z)translate([24,0])rrect(62,16);
  for(i=[0:4])translate([i*12,0,0])pinhole(gauge[i]);}
 for(i=[0:4])translate([i*12,0,thickness-split_z-.01])linear_extrude(.6)text(str(gauge[i]==5?"5.0":gauge[i]),size=4.6,font=font,halign="center",valign="center");
}
module rrect(w,h){offset(r=2)square([w-4,h-4],center=true);}
module lower(){
 union(){section(0,0,floor_z+.015);section(chamber_d,floor_z,split_z-floor_z+.015);}
}
module upper(){
 // Upper layer is printed separately, flat on the bed; no hidden support.
 difference(){
  section(throat_d,split_z,thickness-split_z,false);
  for(p=dowels())translate([p[0],p[1],split_z])pinhole();
 }
}
module deck(){union(){tabtrim()lower();pins();upper();}}
module greenliner(){
 // Green floor & lower chamber walls. This is an aligned multi-material
 // volume, not a free-standing part; import as part of ONE object.
 intersection(){
  linear_extrude(split_z+.015)body2(true);
  union(){
    translate([0,0,floor_z-.65])linear_extrude(.665)cavity2(chamber_d+1.25);
    translate([0,0,floor_z])linear_extrude(split_z-floor_z+.015)difference(){cavity2(chamber_d+1.25);cavity2(chamber_d);}
  }
 }
}
module whitebody(){difference(){deck();greenliner();}}
function category(n)=n%10==0?"red":n%5==0?"lime":"black";
module marks(which="all",z=thickness-.025,h=.825){
 translate([0,0,z])linear_extrude(h)union(){
  if(which=="all"||which=="black"){
   hull(){translate([join_left?.8:pitch/2,29])circle(d=1.5);translate([join_right?L-.8:L-pitch/2,29])circle(d=1.5);}
   for(i=[0:count-1])translate([(i+.5)*pitch,29])hull(){translate([0,-3.3])circle(d=1.5);translate([0,3.3])circle(d=1.5);}
  }
  for(i=[0:count-1]){
   n=start_value+i*step_value;
   if(which=="all"||which==category(n))translate([(i+.5)*pitch,16.2])scale([n>=100?.60:n>=10?.76:1,1])text(str(n),size=n>=100?9.3:n>=10?12.8:15.5,font=font,halign="center",valign="center");
  }
 }
}
if(part=="solid")union(){deck();marks();}
else if(part=="white")whitebody();
else if(part=="green")greenliner();
else if(part=="black"||part=="red"||part=="lime")marks(part,thickness,.8);
else if(part=="bottom")union(){tabtrim()lower();pins();}
else if(part=="bottomwhite")union(){tabtrim()difference(){lower();greenliner();}pins();}
else if(part=="cap")cap();
else if(part=="gauge_pin")gauge_pin();
else if(part=="gauge_holes")gauge_holes();
else if(part=="bottomgreen")greenliner();
else if(part=="top")translate([0,0,-split_z])union(){upper();marks();}
else if(part=="topwhite")translate([0,0,-split_z])upper();
else if(part=="topblack"||part=="topred"||part=="toplime")marks(part=="topblack"?"black":part=="topred"?"red":"lime",thickness-split_z,.8);
else {color("white")whitebody();color("green")greenliner();color("black")marks("black",thickness,.8);color("red")marks("red",thickness,.8);color("lime")marks("lime",thickness,.8);}
