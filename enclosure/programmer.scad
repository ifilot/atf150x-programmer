// ATF150X rev2. mm, origin at lower left of Leonardo, viewed from above.
part="assembly"; // assembly, exploded, base, lid, marks, shield, leonardo
idc_width=16;     // clear opening across three columns
idc_depth=12;     // clear opening across two rows
ribbon_width=10;  // cable relief, both exit directions
ribbon_span=21;
stack=12.6;       // top surface to top surface
socket_height=8.5;
cap_height=5;
lid_thickness=3;
headroom=socket_height-lid_thickness; // rim flush with lid
caps=[[37.465,40.6,0],[36.195,11.39,0],[50.165,25.36,90],[20.955,25.4,90]];
play=0.3;         // vertical travel before shield hits stops
rim_height=1.6;   // engagement below seam
rim_gap=0.25;     // clearance per side
rim_wall=1.4;
rim_bevel=0.4;
pilot=2.6;        // tap M3 x 0.5 or tune for plastic
peg=2.65;
engrave=true;
$fn=56;
mounts=[[13.97,2.54],[15.24,50.8],[66.04,7.62],[66.04,35.56]];
posts=[for(x=[-5,73.58],y=[-1.6,54.94]) [x,y]];
u4=[35.77,25.785];
j1=[5.715,21.55];
floor_t=2.4;
board_z=6.9; // 26.6 mm seam on the 0.2 mm layer grid
pcb=1.6;
shield_z=board_z+pcb+stack;
seam=shield_z+headroom;
top=seam+lid_thickness;
assert(headroom>cap_height+play,"Insufficient clearance over capacitors");
assert(headroom>play && stack>2 && play>=0);
module at(p,z=0) { translate([p.x,p.y,z]) children(); }
module rr(w,h,r) { offset(r) square([w-2*r,h-2*r],center=true); }
module shell(z,h,a,b) {
    // Chamfer at each end
    hull() for(v=[[0,a],[a,0],[h-b,0],[h,b]])
        translate([34.29,26.67,z+min(v.x,h-.01)])
            linear_extrude(.01) rr(88.58-2*v.y,68.54-2*v.y,6-v.y);
}
module port(y,z,w,h) {
    translate([-11,y,z]) rotate([90,0,90]) linear_extrude(5) rr(w,h,1.3);
}
// Shared profile keeps the lid register concentric with the base cavity.
module cavity(inset=0) {
    translate([34.29,26.67]) rr(83.78-2*inset,63.74-2*inset,3.6-inset);
}
module locating_rim(){
    assert(rim_gap>0 && rim_bevel<rim_height && rim_wall>rim_bevel);
    translate([0,0,seam-rim_height]) difference(){
        // Chamfer the entering edge and overlap the lid by 0.2 mm.
        hull() for(v=[[0,rim_bevel],[rim_bevel,0],[rim_height+.19,0]])
            translate([0,0,v.x]) linear_extrude(.01) cavity(rim_gap+v.y);
        translate([0,0,-.1]) linear_extrude(rim_height+.4) cavity(rim_gap+rim_wall);
        for(p=posts) at(p,-.1) cylinder(r=4+rim_gap+.4,h=rim_height+.4);
    }
}
module base(){
    difference(){
        union(){
            difference(){
                shell(0,seam,1,.35);
                translate([0,0,floor_t]) linear_extrude(seam) cavity();
            }
            for(p=posts) at(p,1) cylinder(d=8,h=seam-1);
            for(p=mounts) at(p,1){
                cylinder(d=5.6,h=board_z-1);
                translate([0,0,board_z-1.1]) cylinder(d1=5.6,d2=4.8,h=1.1);
                translate([0,0,board_z-1]) cylinder(d=peg,h=2.1);
                translate([0,0,board_z+1.1]) cylinder(d1=peg,d2=peg-.55,h=.3);
            }
        }
        for(p=posts) at(p,seam-10){
            cylinder(d=pilot,h=11);
            translate([0,0,9.4]) cylinder(d1=pilot,d2=pilot+1.4,h=.7);
        }
        port(38.1,board_z+pcb+1.5,17,10);
        port(8.382,board_z+pcb+5.4,12.8,13.8);
    }
}
module marks(){
    translate([u4.x,42]) polygon([[-1.8,2],[0,0],[1.8,2]]);
    for(i=[0:2]) translate([3+i*2.7,51]) polygon([[0,0],[1.7,0],[3.5,6],[1.8,6]]);
}
module ink() {translate([0,0,top-.4]) linear_extrude(.4) marks();}
module lid(){
    difference(){
        union(){
            shell(seam,lid_thickness,.35,.85);
            locating_rim();
            for(p=mounts) at(p,shield_z+play) cylinder(d=4.8,h=headroom-play+1);
        }
        for(p=posts) {
            at(p,seam-1) cylinder(d=3.6,h=5);
            at(p,top-1.2) cylinder(d=6.6,h=2);
        }
        for(spec=[[u4,26,26],[j1,idc_width,idc_depth],[j1,ribbon_width,ribbon_span]]) at(spec[0],seam-1) {
            linear_extrude(5) rr(spec[1],spec[2],1.2);
            hull() for(i=[0,2]) translate([0,0,2.5+i])
                linear_extrude(.01) rr(spec[1]+2*i,spec[2]+2*i,1.2+i);
        }
        for(i=[0:6]) translate([58.6,12+i*4.4,seam-1]) rotate([0,0,16])
            linear_extrude(5) rr(9.8,1.9,.94);
        if(engrave) translate([0,0,top-.4]) linear_extrude(1) marks();
    }
}
module board(sh){
    linear_extrude(pcb) difference(){
        polygon([[0,0],[66.04,0],[66.04,sh?1.27:2.54],[68.58,sh?3.81:5.08],
        [68.58,sh?38.1:37.846],[66.04,sh?40.64:40.386],[66.04,51.816],[64.516,53.34],[0,53.34]]);
        if(sh) translate([-1,31.75]) square([11.541,12.7]);
        for(p=mounts) translate(p) circle(d=3.2);
    }
}
module assembly(d){
    color("#263243") base();
    color("teal") translate([0,0,board_z+d]) board(false);
    translate([0,0,shield_z+2*d]){
        color("seagreen") translate([0,0,-pcb]) board(true);
        color("orange") for(c=caps)
            translate([c.x,c.y,0]) rotate([0,0,c.z])
                linear_extrude(cap_height) square([6,2.25],true);
        color("#202020") {
            at(u4) linear_extrude(socket_height) difference(){square(23.5,true);square(18.42,true);}
            at(j1) linear_extrude(2.54) square([7.62,5.08],true);
        }
    }
    color("gold") at(j1,shield_z+2*d+2.54)
        for(x=[-2.54,0,2.54],y=[-1.27,1.27])
            translate([x,y]) linear_extrude(6) square(.64,true);
    translate([0,0,3*d]) { color("ivory") lid(); if(engrave) color("#ff6333") ink(); }
}
if(part=="base") base();
if(part=="lid") translate([0,53.34,top]) rotate([180,0,0]) lid();
if(part=="marks") ink();
if(part=="shield") board(true);
if(part=="leonardo") board(false);
if(part=="assembly") assembly(0);
if(part=="exploded") assembly(30);

// Coincident boundaries for the two filament volumes of each part.
module band_region() {
    translate([-20,-20,seam-1.2]) cube([120,100,2]);
}
if(part=="body") difference(){base();band_region();}
if(part=="band") intersection(){base();band_region();}
if(part=="inlays") translate([0,53.34,top]) rotate([180,0,0]) ink();
