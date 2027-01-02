// Character-shaped, wide, flat grips with integrated peg. Original illustrations.
// Front faces print DOWN. Colors are optional inlaid volumes, not loose decorations.
character="frog";
part="solid"; // body, face, solid, base, cream, pink, yellow, dark, light, preview
peg_d=4.8; foot_d=7.7; peg_h=5.6; body_h=5.8; detail_h=.8; figure_scale=.70;
$fn=72;
module at(x,y){translate([x,y])children();}
module el(rx,ry){scale([rx,ry])circle(1);}
module rr(w,h,r){offset(r=r)offset(delta=-r)square([w,h],center=true);}
module stroke(points,r=.7){for(i=[0:len(points)-2]) hull(){translate(points[i])circle(r);translate(points[i+1])circle(r);}}
module frog(){
    union(){
        at(0,-2)el(20.5,15.4);
        for(x=[-10.6,10.6])at(x,8.5)circle(8.9);
    }
}
module rabbit(){
    union(){
        at(0,-4.5)el(17.8,15.5);
        at(-7.5,14)rotate(13)el(6.6,15.5);
        at(7.5,14)rotate(-13)el(6.6,15.5);
    }
}
module car(){
    union(){
        hull(){at(-18,-4)circle(5.7);at(17,-4)circle(6.4);at(-16,1)circle(5.7);at(17,1)circle(5.2);}
        hull(){at(-11,6)circle(4);at(-6,12)circle(5);at(4,12.5)circle(5);at(12,5)circle(5);}
        for(x=[-12.3,12.3])at(x,-9.5)circle(6.8);
    }
}
module ladybug(){
    union(){
        at(0,-2)el(18.5,18.0);
        at(0,14)el(11.4,8.2);
        for(x=[-6.7,6.7])hull(){at(x,18)circle(2.6);at(x*1.4,23)circle(2.6);}
    }
}
module apple(){
    union(){
        hull(){at(-10,0)el(11.5,16);at(0,-9)el(14.5,13);at(10,0)el(11.5,16);}
        at(-7,8)el(12.5,9);at(7,8)el(12.5,9);
        hull(){at(0,13)circle(2.2);at(1,22)circle(2.7);}
        at(10,21)rotate(33)el(10,5);
    }
}
module doll(){
 union(){
  // A little storybook figurine, with a rounded head and visible limbs.
  at(0,16.3)el(11.6,12.2);
  hull(){at(0,7)circle(4.8);at(0,0)circle(5.8);}
  hull(){at(-5.2,-1)circle(4.5);at(5.2,-1)circle(4.5);at(-10.6,-15.2)circle(4.3);at(10.6,-15.2)circle(4.3);}
  for(x=[-1,1]){
    hull(){at(x*6.3,1.2)circle(3.9);at(x*12,2.1)circle(3.3);at(x*16.7,4.3)circle(3.3);}
    hull(){at(x*5.5,-16)circle(3.7);at(x*7.3,-23.8)el(3.7,4.7);}
  }
 }
}
module dolldress(){
 union(){
  hull(){at(-4.6,-.9)circle(3.1);at(4.6,-.9)circle(3.1);at(-9.4,-13.1)circle(2.9);at(9.4,-13.1)circle(2.9);}
  for(x=[-8,-4,0,4,8])at(x,-15.05+abs(x)*.09)circle(2.7);
 }
}
module rocket(){
 union(){
 hull(){at(0,24)circle(2.8);at(0,5)el(13,14);at(0,-11)el(10.5,12);}
 for(x=[-1,1])hull(){at(x*8,-7)circle(4);at(x*15,-17)circle(4);at(x*8,-19)circle(3);}
 at(0,-20)rr(13,10,3);
 }
}
module kangaroo(){
 union(){
  // Rounded profile with long tail, ears and tucked legs.
  at(-1,-5)rotate(-13)el(13,19);
  hull(){at(5,7)circle(8);at(10,18)circle(8);}
  at(13,17)el(10,8.8);
  hull(){at(16,15)circle(6.5);at(22,12.5)circle(4.9);}
  at(7,29)rotate(17)el(4.5,13);
  at(15,29)rotate(-12)el(4,11);
  hull(){at(-7,-15)circle(6.8);at(-22,-19)circle(5.1);}
  hull(){at(-22,-19)circle(5.1);at(-32,-15)circle(3.9);}
  hull(){at(-32,-15)circle(3.9);at(-37,-7)circle(2.6);}
  hull(){at(3,-16)circle(8);at(14,-20)el(8.5,4.7);}
  hull(){at(7,-1)circle(4.2);at(17,-7)circle(4);}
 }
}
module horse(){
 union(){
  // Rounded, playful pony with four sturdy legs and cute mane.
  at(-4,-5)el(16,10.2);
  hull(){at(5,0)circle(7.6);at(10,15)circle(6.8);}
  at(14,14)rotate(-12)el(10.7,7.3);
  at(19,11)el(7.8,5.5);
  at(8.4,23)rotate(10)el(3.5,7.3);
  at(14.6,22)rotate(-16)el(3.4,6.7);
  for(x=[-13,-6,4,10])hull(){at(x,-9)circle(3.8);at(x+(.12*x),-17)circle(3.5);}
  hull(){at(-17,-3)circle(4.3);at(-23,0)circle(3.8);at(-26,-6)circle(3.2);at(-26,-12)circle(3.3);}
  for(y=[4,9,14,18])at(3.5,y)circle(4.0);
 }
}
module dolphin(){
 union(){
  // Upward arc with blunt beak, dorsal fin, flipper and a forked tail.
  hull(){at(-15,-9)circle(6);at(-4,0)circle(10.5);at(9,7.2)circle(9.6);}
  at(14,7)el(9.2,7.5);
  hull(){at(17,4.5)circle(5.1);at(26,5.8)circle(3.2);}
  hull(){at(-14,-8)circle(5.8);at(-22,-16)circle(3.7);}
  hull(){at(-21,-15)circle(3.6);at(-31,-13)circle(3);at(-26,-7)circle(2.5);}
  hull(){at(-21,-15)circle(3.6);at(-24,-22)circle(3);at(-15,-21)circle(2.4);}
  hull(){at(-4,6)circle(4);at(-10,17)circle(3.2);at(1,9)circle(4);}
  hull(){at(4,-3)circle(4.3);at(-2,-12)circle(3);at(8,-8)circle(3);}
 }
}
// ---- Extra set for white, green, black and red ----
module smile(y,w=3){stroke([[-w,y+1.3],[-w*.55,y+.3],[0,y],[w*.55,y+.3],[w,y+1.3]],.65);}
module eyes(x,y,r=1.9){for(k=[-1,1])at(k*x,y)el(r,r*1.15);}
module penguin(){
 at(0,-4)el(15,16.5);at(0,11)circle(11.5);
 for(k=[-1,1]){at(k*6.5,-19)el(6.3,4.4);hull(){at(k*12,2)circle(3.2);at(k*18,-9)circle(2.8);}}
}
module pandahead(){at(0,-1)el(19,16.5);}
module panda(){pandahead();for(x=[-13,13])at(x,12.5)circle(6.9);}
module turtle(){
 hull(){at(-13,-6)circle(5);at(8,-6)circle(5);at(-3,3)el(13.5,12);}
 hull(){at(9,-5)circle(4.5);at(16,3)circle(5);}
 at(18,6)circle(7.4);
 for(x=[-11,6])hull(){at(x,-7)circle(4);at(x,-10.8)circle(3.8);}
 hull(){at(-16,-7)circle(3);at(-21.5,-8.5)circle(1.9);}
}
module dinosaur(){
 at(-3,-6)el(14,10.2);
 hull(){at(6,-3)circle(7);at(12,12)circle(5.2);}
 at(15.5,15)el(8.6,6.6);
 hull(){at(-12,-6)circle(6);at(-20,-3)circle(4);}hull(){at(-20,-3)circle(4);at(-26,4)circle(2.3);}
 for(x=[-10,5])hull(){at(x,-9)circle(4.2);at(x,-14)circle(4);}
 for(p=[[-11,2],[-3.5,4.5],[4,6]])at(p[0],p[1])circle(4.3);
}
module strawleaf(){for(a=[-75,-38,0,38,75])at(0,13.5)rotate(a+180)at(0,4.5)el(2.9,5.6);at(0,13.5)circle(3.6);}
module strawberry(){hull(){for(x=[-9,9])at(x,5)circle(9.8);at(0,-15)circle(5.5);}at(0,13.5)circle(5.6);}
module slice(r){intersection(){at(0,10)circle(r);at(0,-20)square([80,60],center=true);}}
module watermelon(){offset(2)offset(-2)slice(21);}
module mushcap(){hull(){for(x=[-13,13])at(x,4.5)circle(6);at(0,9)el(15,13);}}
module mushroom(){mushcap();hull(){for(x=[-6.5,6.5])at(x,-10)circle(6);for(x=[-5.5,5.5])at(x,2)circle(5);}}
module football(){circle(18.5);}
module outline(){
 if(character=="penguin")penguin();if(character=="panda")panda();
 if(character=="turtle")turtle();if(character=="dinosaur")dinosaur();
 if(character=="strawberry")strawberry();if(character=="watermelon")watermelon();
 if(character=="mushroom")mushroom();if(character=="football")football();

    if(character=="horse")horse();if(character=="dolphin")dolphin();
    if(character=="kangaroo")kangaroo();
    if(character=="frog")frog();
    if(character=="rabbit")rabbit();
    if(character=="car")car();
    if(character=="ladybug")ladybug();
    if(character=="apple")apple();
    if(character=="doll")doll();if(character=="rocket")rocket();
}
module cream(){
 if(character=="penguin"){at(0,-6)el(9.8,11);for(x=[-4.1,4.1])at(x,11.5)circle(5.6);}
 if(character=="turtle")for(p=[[-11,2.5,2.7],[-3,7.5,3.1],[5,2.5,2.7],[-3,-.2,2.3]])at(p[0],p[1])circle(p[2]);
 if(character=="dinosaur")for(p=[[-10,-5,2.1],[-3.5,-8.5,1.7],[-2,-2.5,2.1]])at(p[0],p[1])circle(p[2]);
 if(character=="strawberry")for(p=[[-12.5,3.5],[12.5,3.5],[-9.5,-5],[9.5,-5],[-4.5,-12],[4.5,-12],[0,-7.5]])at(p[0],p[1])el(1.05,1.6);
 if(character=="watermelon")slice(18.2);
 if(character=="horse"){at(20,11)el(5.7,3.7);}
 if(character=="dolphin"){hull(){at(-12,-7)circle(2.4);at(0,-5)circle(4);at(12,1.5)circle(4);at(22,4)circle(2.2);}}

    if(character=="kangaroo"){at(4,-4)rotate(-14)el(7.3,13.2);at(19,12.5)el(5.6,3.9);}

    if(character=="frog")for(x=[-11,11])at(x*.96,8.5)el(4.8,5.2);
    if(character=="rabbit")at(0,-9)el(7.4,5);
    if(character=="car"){hull(){at(-9.5,6.3)circle(2.4);at(-5.5,11)circle(2.5);at(-3.5,11)circle(2.5);at(-3.5,6.3)circle(2.4);} hull(){at(3.8,6.3)circle(2.4);at(3.8,11)circle(2.5);at(5.8,10.8)circle(2.3);at(10,6.3)circle(2.3);}}
    if(character=="apple"){at(-10,5)rotate(-30)el(2.8,6);}
 if(character=="doll"){for(x=[-4.9,4.9])at(x,12.4)el(1.35,.8);}
 if(character=="rocket"){at(0,4)circle(7.4);}

}
module pink(){
 if(character=="penguin"){at(0,7.6)el(3.2,2.1);for(x=[-7,7])at(x,-19.3)el(4,2.3);}
 if(character=="panda")for(x=[-12.3,12.3])at(x,-7)el(2.5,1.7);
 if(character=="turtle")at(14.6,4.3)el(1.6,1.1);
 if(character=="dinosaur")for(p=[[-11,2.7],[-3.5,5.2],[4,6.7]])at(p[0],p[1])circle(2.5);
 if(character=="watermelon")slice(16.2);
 if(character=="mushroom")intersection(){mushcap();at(0,23)square([60,46],center=true);}
 if(character=="horse"){at(8.4,23)rotate(10)el(1.6,4.7);at(14.6,22)rotate(-16)el(1.4,4.3);at(16.3,10.1)el(1.6,1.0);}

    if(character=="kangaroo"){at(7,29)rotate(17)el(2.3,9.5);at(15,29)rotate(-12)el(1.9,7.8);}

    
    if(character=="rocket"){at(0,21.5)el(4.8,4);for(x=[-1,1])hull(){at(x*11,-11)circle(2.4);at(x*15,-17)circle(3);at(x*9,-18)circle(2.4);}}
    if(character=="doll")dolldress();
    if(character=="rabbit"){
        at(-7.5,15)rotate(13)el(3.5,11);
        at(7.5,15)rotate(-13)el(3.5,11);
        
        at(0,-7)el(2.8,2.1);
    }
}
module yellow(){
    if(character=="car"){at(19,0)el(2.2,1.7);}
 if(character=="rocket")at(0,-21)rr(8.5,6,2.5);
 if(character=="doll"){at(0,-8.2)union(){for(a=[0:72:288])rotate(a)translate([0,2.2])circle(1.35);circle(1.7);}}
    
}
module dark(){
 if(character=="penguin")eyes(3.8,12);
 if(character=="panda"){
  difference(){for(x=[-13,13])at(x,12.5)circle(6.9);offset(delta=1)pandahead();}
  for(k=[-1,1])at(k*7.4,1.2)rotate(k*-28)el(4.1,5.5);
  at(0,-4.6)el(2.7,1.9);stroke([[0,-5],[0,-8]],.65);at(0,-8.6)smile(0);
 }
 if(character=="turtle"){
  stroke([[-15,-5],[-9,-6.2],[-3,-6.6],[3,-6.2],[9.5,-4.6]],.7);
  at(19.2,8)el(1.6,1.9);stroke([[16.5,2.6],[18.4,1.7],[20.6,2]],.62);
 }
 if(character=="dinosaur"){at(15.8,16.8)el(1.6,1.9);stroke([[14.8,12.2],[17.3,11.3],[20,12.2]],.65);}
 if(character=="strawberry"){eyes(5,1.2);at(0,-3.2)smile(0);}
 if(character=="watermelon"){eyes(5,2.5);at(0,-2)smile(0);
  for(p=[[-11,4],[11,4],[-7.5,-2.2],[7.5,-2.2],[0,5.5]])at(p[0],p[1])el(.9,1.4);}
 if(character=="mushroom"){eyes(4,-5,1.7);at(0,-9.5)smile(0,2.6);}
 if(character=="football"){
  circle(6,$fn=5);
  for(a=[0:72:288])rotate(a){stroke([[5,0],[12,0]],.7);at(16.6,0)rotate(36)circle(5.6,$fn=5);
   stroke([[14,-4],[11.5,-8.35]],.7);stroke([[14,4],[11.5,8.35]],.7);}
 }
 if(character=="horse"){
  for(y=[4,9,14,18])at(3.5,y)circle(3.45);
  at(8.7,18.9)rotate(-20)el(4.6,2.5);
  hull(){at(-19,-1.9)circle(2.7);at(-23.6,-1.6)circle(2.8);at(-25,-6.4)circle(2.65);at(-25.8,-11.2)circle(2.1);}
  for(x=[-13,-6,4,10])at(x+(.12*x),-16.8)el(2.9,2.4);
  at(15.3,15.8)el(1.85,2.05);at(23,11.4)el(1.0,1.3);
  stroke([[20,9.2],[22,8.8],[24,9.3]],.55);
 }
 if(character=="dolphin"){
  at(14.8,9)el(1.7,1.9);
  stroke([[17,2],[20,2.3],[23,3.5]],.62);
  stroke([[3,-2],[1,-5],[-1,-7.5]],.62);
 }

    if(character=="kangaroo"){at(15.5,18.5)el(2.15,2.4);at(24,13)el(2.3,1.8);stroke([[21,10],[18.5,9.4],[16.5,10.4]],.62);stroke([[-2,-9],[3,-11],[9,-10]],.65);}

    if(character=="frog"){for(x=[-10.6,10.6])at(x+.35,8.5)el(2.55,2.8);stroke([[-9,-4.8],[-6,-7],[-3,-8.1],[0,-8.5],[3,-8.1],[6,-7],[9,-4.8]],.72);}
    if(character=="rabbit"){for(x=[-6.7,6.7])at(x,-2)el(2,2.6);stroke([[0,-9],[0,-11],[-3.5,-13]],.9);stroke([[0,-11],[3.5,-13]],.9);}
    if(character=="car"){for(x=[-12.3,12.3])at(x,-9.5)circle(5.85);at(1,-1)rr(4.8,1.4,.7);}
    if(character=="ladybug"){
        at(0,14)el(11.4,8.2);
        for(x=[-6.7,6.7])hull(){at(x,18)circle(2.6);at(x*1.4,23)circle(2.6);}
        stroke([[0,-20],[0,8]],.95);
        for(x=[-1,1])for(y=[-11,-2,6]) at(x*(y==6?6.9:8.7),y)circle(y==-2?3.2:2.8);
    }
    if(character=="apple")hull(){at(0,13)circle(2.2);at(1,22)circle(2.7);}
 if(character=="doll"){
  for(x=[-4.2,4.2])stroke([[x-1.9,15.3],[x-1.5,16.8],[x,17.45],[x+1.5,16.8],[x+1.9,15.3]],.58);
  stroke([[-1.7,11.5],[0,10.9],[1.7,11.5]],.57);
 }
 if(character=="rocket"){at(0,4)difference(){circle(7.2);circle(5.6);}at(0,-14)rr(12,3,1.2);}

}
module light(){
 if(character=="penguin")for(x=[-3.8,3.8])at(x-.5,12.8)circle(.75);
 if(character=="panda")for(k=[-1,1])at(k*6.7,2.4)circle(1.7);
 if(character=="strawberry")strawleaf();
 if(character=="mushroom")for(p=[[0,14.5,3.4],[-10,8,2.9],[10,8,2.9],[0,5.8,2.2]])at(p[0],p[1])circle(p[2]);
 if(character=="horse")at(14.9,16.45)circle(.61);
 if(character=="dolphin")at(14.4,9.6)circle(.59);

    if(character=="kangaroo")at(15,19.3)circle(.82);

    if(character=="frog")for(x=[-10.6,10.6])at(x-.5,9.5)circle(.86);
    if(character=="rabbit")for(x=[-6.7,6.7])at(x-0.7,-.7)circle(1);
    if(character=="car")for(x=[-12.3,12.3])at(x,-9.5)circle(2.6);
    if(character=="ladybug"){for(x=[-4.2,4.2])at(x,15.3)circle(1.65);}
    if(character=="apple")at(10,21)rotate(33)el(9.5,4.6);
 if(character=="doll"){
  // Rounded little collar, plus a ribbon tied at the side.
  hull(){at(-5.0,4.1)circle(2.1);at(5.0,4.1)circle(2.1);at(0,2.6)circle(2.2);}
  at(6,1.1)rotate(20)el(2.6,4.2);
  at(9,1.6)rotate(45)el(2.6,4);
 }
 if(character=="rocket")at(0,4)circle(5.3);

}
module mask(i){
    if(i==0)cream();if(i==1)pink();if(i==2)yellow();if(i==3)dark();if(i==4)light();
}
module region(i){
    intersection(){
        offset(delta=-1.75)outline();
        difference(){mask(i);if(i<4)for(j=[i+1:4])mask(j);}
    }
}
module planar(){scale([figure_scale,figure_scale])mirror([1,0,0])children();}
module skin(){planar()outline();}
module peg(){
 // Keep the figure within 5.9 mm below its peg, or it rides on the tick marks.
 y=(character=="car"?-5:character=="doll"?-12:character=="rabbit"?-11.65:character=="ladybug"?-11.65:character=="apple"?-13.65:character=="rocket"?-16.65:
   // extra set: 8.35 above the lowest point
   character=="penguin"?-15:character=="panda"?-9.15:character=="turtle"?-6.2:character=="dinosaur"?-9.65:
   character=="strawberry"?-12.15:character=="watermelon"?-2.65:character=="mushroom"?-7.65:character=="football"?-10.15:character=="kangaroo"?-8:character=="horse"?-5:character=="dolphin"?-1:-9)*figure_scale;
 translate([0,y,body_h-.08])cylinder(h=3.28,d=peg_d);
 translate([0,y,body_h-.08])cylinder(h=.78,d1=6.1,d2=peg_d);
 translate([0,y,body_h+3.1])cylinder(h=1.5,d1=peg_d,d2=foot_d);
 translate([0,y,body_h+4.58])cylinder(h=peg_h-4.58,d=foot_d);
}
// The front is flat and the outline is rounded through several Z layers.
// Small curved steps correspond to standard 0.20 mm FDM layers.
module shape(first=0){ // first: number of 0.2 mm face layers to leave out
 union(){
  for(i=[first:4]){
    z=i*.20;
    r=1.0-sqrt(max(0,1-pow(1-z,2)));
    translate([0,0,z])linear_extrude(.205)offset(delta=-r)skin();
  }
  translate([0,0,1.0])linear_extrude(body_h-2.0+.01)skin();
  for(i=[0:4]){
    z=i*.2;
    r=1.0-sqrt(max(0,1-pow(z+.2,2)));
    translate([0,0,body_h-1+z])linear_extrude(.205)offset(delta=-r)skin();
  }
  peg();
 }
}
// Kept as two differences of the outline: OpenSCAD 2021.01 returns nothing for a
// union whose last member is empty (figures without "light" details).
module allregions(){
 intersection(){
  offset(delta=-1.75)outline();
  difference(){square(200,center=true);difference(){square(200,center=true);cream();pink();yellow();dark();light();}}
 }
}
if(part=="solid"){
 difference(){shape();translate([0,0,-.05])linear_extrude(.55)planar()allregions();}
}
// Face-only colouring: one-colour body, and a face layer detail_h thick that
// holds the character's own colour around the inlaid details.
else if(part=="body"){
 shape(round(detail_h/.2));
}
else if(part=="face"){
 n=round(detail_h/.2);
 union()for(i=[0:n-1])translate([0,0,i*.2])linear_extrude(i<n-1?.205:.2)difference(){
  offset(delta=-(1-sqrt(1-pow(1-i*.2,2))))skin();
  planar()allregions();
 }
}
else if(part=="base"){
 difference(){shape();translate([0,0,-.05])linear_extrude(detail_h+.05)planar()allregions();}
}
else if(part=="cream")linear_extrude(detail_h)planar()region(0);
else if(part=="pink")linear_extrude(detail_h)planar()region(1);
else if(part=="yellow")linear_extrude(detail_h)planar()region(2);
else if(part=="dark")linear_extrude(detail_h)planar()region(3);
else if(part=="light")linear_extrude(detail_h)planar()region(4);
