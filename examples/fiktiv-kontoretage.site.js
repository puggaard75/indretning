/*<SITE>*/
// Eksempel på en ekstra etage: en opdigtet kontoretage på 40 × 14 m. Bygges til docs/fiktiv-kontoretage/.
const SITE = {
  name: 'demo-kontoret',
  title: 'Demo · fiktiv kontoretage',
  bounds: { x:60, y:70, w:1312, h:510 },
  artifactUrl: '',
  teams: () => [{id:'t1',name:'Team Nord',color:PALETTE[1]},{id:'t2',name:'Team Syd',color:PALETTE[2]},{id:'t3',name:'Projekt',color:PALETTE[0]},{id:'t4',name:'Ledelse',color:PALETTE[3]}],
  areas: () => [
    { id:'an', name:'Team Nord', color:'#2f6fd6', x:322, y:124, w:338, h:150 },
    { id:'as', name:'Team Syd',  color:'#3d9a6a', x:322, y:356, w:338, h:150 },
    { id:'al', name:'Ledelse',   color:'#d0832b', x:680, y:124, w:220, h:150 },
    { id:'ap', name:'Projekt',   color:'#8b5cc7', x:680, y:356, w:220, h:150 },
  ],
  furniture: f => [
    // Team Nord og Team Syd: 4-mands øer
    f('bord4',345,140), f('bord4',455,140), f('bord4',565,140),
    f('bord4',345,372), f('bord4',455,372), f('bord4',565,372),
    // Ledelse og Projekt
    f('enkelt',720,160), f('enkelt',800,160), f('enkelt',720,215,180), f('bord2',830,210),
    f('bord2',710,385), f('bord2',820,385), f('bord2',765,420,90),
    // Mødezone og lounge
    f('moedeo',950,165), f('moedeo',950,235), f('hojbord',1040,175,90),
    f('ovalbord',960,400), f('sofa',1060,385,90), f('puf',1050,450),
    // Mødelokaler
    f('rundbord',172,178), f('ovalbord',150,400),
    // Planter
    f('plante',665,292), f('plante',905,292), f('plante',1095,130), f('plante',310,292),
  ],
  draw({ wall, thin, rect, door, label }) {
    // ydervægge og vinduesbånd
    wall('M100 100 L1332 100 L1332 531 L100 531 Z');
    thin('M100 112 L1332 112'); thin('M100 519 L1332 519');
    [450,700,950].forEach(x => { rect(x-3,112,6,9,'col'); rect(x-3,510,6,9,'col'); });
    // mødelokaler til venstre
    wall('M300 100 L300 270 M300 310 L300 360 M300 400 L300 531'); wall('M100 330 L300 330');
    door(300,270,22,90,-1); door(300,360,22,90,1);
    // køkken, trappe og toiletter til højre
    wall('M1132 100 L1132 250 M1132 290 L1132 531'); door(1132,250,22,90,1);
    wall('M1132 315 L1332 315');
    rect(1296,120,24,150); thin('M1296 170 L1320 170 M1296 220 L1320 220');
    rect(1145,330,75,185); for (let y = 342; y < 515; y += 11) thin(`M1145 ${y} L1220 ${y}`);
    wall('M1232 315 L1232 531'); thin('M1232 387 L1332 387 M1232 459 L1332 459');
    door(1232,330,16,0,1); door(1232,402,16,0,1); door(1232,474,16,0,1);
    // tekster
    label(118,132,'Mødelokale 1'); label(118,352,'Mødelokale 2'); label(1150,132,'Køkken');
    label(1150,326,'Trappe'); label(1258,348,'Toiletter');
    label(100,560,'Demo · fiktiv kontoretage · 40 × 14 m','lbl2');
  },
};
/*</SITE>*/
