// Stilul hărții offline HydroTM (schema OpenMapTiles, generată cu tools/harta/build.py).
// Culori apropiate de Esri World Street Map; modul întunecat e desenat separat (nu inversat).
function hartaStil(dark,src,glyphs){
  const C=dark?{
    bg:'#1b1e22',res:'#202429',ind:'#23262b',com:'#262329',cem:'#1f2822',hos:'#2b2326',sch:'#29271f',mil:'#262222',
    wood:'#1c2a20',grass:'#1f2c22',wet:'#1d2a2a',sand:'#2a271f',park:'#1e2b21',
    water:'#173a55',wway:'#2b5d84',bld:'#2a2e34',bldL:'#353a41',
    mw:'#a0702f',mwC:'#5c3e1c',tr:'#8c6f31',trC:'#4f3f1f',pr:'#7f6c36',prC:'#4a3f22',se:'#615a3e',seC:'#3a3628',
    te:'#4c5158',teC:'#2a2e34',mi:'#40454c',miC:'#272a2f',sv:'#373b41',svC:'#24272b',path:'#6d685f',track:'#70675a',
    rail:'#62666b',railD:'#1b1e22',bnd:'#7f6b85',run:'#30343a',
    txt:'#d4d8dd',halo:'#1b1e22',city:'#f1f3f5',vil:'#dadde2',sub:'#a2a8b0',wtxt:'#86b6dd',hn:'#8f949b',poi:'#aaa196'
  }:{
    bg:'#f3f0ea',res:'#ece7df',ind:'#e7e3dc',com:'#ede4e6',cem:'#dce6d1',hos:'#f4e2e2',sch:'#f3ecd8',mil:'#efe2dc',
    wood:'#cde1bc',grass:'#d9eac8',wet:'#d4e6df',sand:'#efe5c9',park:'#d3e8c1',
    water:'#a8c8e6',wway:'#8db5db',bld:'#e2dad0',bldL:'#d2c7ba',
    mw:'#f5b067',mwC:'#c27b35',tr:'#f8cd73',trC:'#c69d4e',pr:'#fbdb83',prC:'#c8a653',se:'#fdeeaa',seC:'#c8b97b',
    te:'#ffffff',teC:'#c1b7aa',mi:'#ffffff',miC:'#cbc2b6',sv:'#ffffff',svC:'#d6cec3',path:'#a5968a',track:'#b29f86',
    rail:'#9c9892',railD:'#ffffff',bnd:'#a48fa6',run:'#d9d5cf',
    txt:'#474747',halo:'#ffffff',city:'#262626',vil:'#3a3a3a',sub:'#6d6d6d',wtxt:'#3c6d9e',hn:'#8a7f72',poi:'#7a6b5b'
  };
  const R=['Noto Sans Regular'],M=['Noto Sans Medium'],I=['Noto Sans Italic'];
  const NAME=['coalesce',['get','name:latin'],['get','name']];
  const cls=(...c)=>['match',['get','class'],c,true,false];
  // lățimi (px) pe zoom, interpolare exponențială
  const W=(...zw)=>['interpolate',['exponential',1.5],['zoom'],...zw];
  // conturul străzii = lățimea + o margine care crește cu zoomul (aceleași trepte)
  const edge=z=>z<=10?.6:z>=18?2.4:z<=14?.6+(z-10)*.25:1.6+(z-14)*.2;
  const WC=(...zw)=>W(...zw.map((v,i)=>i%2?+(v+edge(zw[i-1])).toFixed(2):v));
  const roads=[ // clasă, culoare, contur, trepte zoom/lățime, zoom minim
    ['service',C.sv,C.svC,[14,1,16,3,18,7],14],
    ['minor',C.mi,C.miC,[12,.5,14,2.5,16,5,18,13],12],
    ['tertiary',C.te,C.teC,[10,.6,12,1.4,14,4,16,7,18,16],10],
    ['secondary',C.se,C.seC,[9,.8,12,1.8,14,5,16,8,18,18],9],
    ['primary',C.pr,C.prC,[7,.6,10,1.6,12,2.4,14,6,16,10,18,22],7],
    ['trunk',C.tr,C.trC,[7,.8,10,2,12,2.8,14,6.5,16,11,18,24],7],
    ['motorway',C.mw,C.mwC,[7,1,10,2.5,12,3.2,14,7,16,12,18,26],7]
  ];
  const L=[
    {id:'bg',type:'background',paint:{'background-color':C.bg}},
    {id:'landuse-res',type:'fill',source:'h','source-layer':'landuse',filter:cls('residential','suburb','neighbourhood','quarter'),paint:{'fill-color':C.res}},
    {id:'landuse-ind',type:'fill',source:'h','source-layer':'landuse',filter:cls('industrial','garages','dam','railway'),paint:{'fill-color':C.ind}},
    {id:'landuse-com',type:'fill',source:'h','source-layer':'landuse',filter:cls('commercial','retail'),minzoom:12,paint:{'fill-color':C.com}},
    {id:'landcover-wood',type:'fill',source:'h','source-layer':'landcover',filter:cls('wood','forest'),paint:{'fill-color':C.wood}},
    {id:'landcover-grass',type:'fill',source:'h','source-layer':'landcover',filter:cls('grass','park','meadow','scrub'),minzoom:10,paint:{'fill-color':C.grass}},
    {id:'landcover-wet',type:'fill',source:'h','source-layer':'landcover',filter:cls('wetland'),paint:{'fill-color':C.wet}},
    {id:'landcover-sand',type:'fill',source:'h','source-layer':'landcover',filter:cls('sand','beach'),paint:{'fill-color':C.sand}},
    {id:'park',type:'fill',source:'h','source-layer':'park',paint:{'fill-color':C.park,'fill-opacity':.7}},
    {id:'landuse-cem',type:'fill',source:'h','source-layer':'landuse',filter:cls('cemetery'),minzoom:12,paint:{'fill-color':C.cem}},
    {id:'landuse-hos',type:'fill',source:'h','source-layer':'landuse',filter:cls('hospital'),minzoom:12,paint:{'fill-color':C.hos}},
    {id:'landuse-sch',type:'fill',source:'h','source-layer':'landuse',filter:cls('school','university','college','kindergarten'),minzoom:12,paint:{'fill-color':C.sch}},
    {id:'landuse-mil',type:'fill',source:'h','source-layer':'landuse',filter:cls('military'),minzoom:11,paint:{'fill-color':C.mil}},
    {id:'landuse-pitch',type:'fill',source:'h','source-layer':'landuse',filter:cls('pitch','stadium','playground'),minzoom:14,paint:{'fill-color':C.grass}},
    {id:'water',type:'fill',source:'h','source-layer':'water',paint:{'fill-color':C.water}},
    {id:'waterway-big',type:'line',source:'h','source-layer':'waterway',filter:cls('river','canal'),
      paint:{'line-color':C.wway,'line-width':W(8,.8,12,2,14,4,18,12)},layout:{'line-cap':'round','line-join':'round'}},
    {id:'waterway-small',type:'line',source:'h','source-layer':'waterway',filter:['!',cls('river','canal')],minzoom:12,
      paint:{'line-color':C.wway,'line-width':W(12,.5,14,1.2,18,4)},layout:{'line-cap':'round','line-join':'round'}},
    {id:'aeroway',type:'fill',source:'h','source-layer':'aeroway',filter:['==',['geometry-type'],'Polygon'],minzoom:11,paint:{'fill-color':C.run}},
    {id:'aeroway-line',type:'line',source:'h','source-layer':'aeroway',filter:['==',['geometry-type'],'LineString'],minzoom:11,
      paint:{'line-color':C.run,'line-width':W(11,1,14,6,18,40)}},
    {id:'building',type:'fill',source:'h','source-layer':'building',minzoom:13,
      paint:{'fill-color':C.bld,'fill-opacity':['interpolate',['linear'],['zoom'],13,0,14,.9],
        'fill-outline-color':['interpolate',['linear'],['zoom'],15,C.bld,16,C.bldL]}},
    {id:'track',type:'line',source:'h','source-layer':'transportation',filter:cls('track'),minzoom:13,
      paint:{'line-color':C.track,'line-width':W(13,.6,16,1.4,18,2.5),'line-dasharray':[3,2]}},
    {id:'path',type:'line',source:'h','source-layer':'transportation',filter:cls('path'),minzoom:15,
      paint:{'line-color':C.path,'line-width':W(15,.6,18,1.6),'line-dasharray':[2,2]}},
  ];
  // străzi: întâi toate contururile, apoi toate umpluturile (intersecții curate); tunelurile mai șterse
  const isT=['==',['get','brunnel'],'tunnel'];
  for(const [c,f,k,w,mz] of roads)L.push({id:'case-'+c,type:'line',source:'h','source-layer':'transportation',minzoom:Math.max(mz,c==='minor'||c==='service'?13:mz),
    filter:['all',cls(c,c+'_construction'),['!=',['get','service'],'parking_aisle']],
    layout:{'line-cap':'round','line-join':'round'},paint:{'line-color':k,'line-width':WC(...w),'line-opacity':['case',isT,.5,1]}});
  L.push({id:'rail',type:'line',source:'h','source-layer':'transportation',filter:cls('rail','transit'),minzoom:10,
    paint:{'line-color':C.rail,'line-width':W(10,.8,14,2,18,4)}});
  L.push({id:'rail-dash',type:'line',source:'h','source-layer':'transportation',filter:cls('rail','transit'),minzoom:14,
    paint:{'line-color':C.railD,'line-width':W(14,1,18,2),'line-dasharray':[3,3]}});
  for(const [c,f,k,w,mz] of roads)L.push({id:'road-'+c,type:'line',source:'h','source-layer':'transportation',minzoom:mz,
    filter:['all',cls(c,c+'_construction'),['!=',['get','service'],'parking_aisle']],
    layout:{'line-cap':'round','line-join':'round'},paint:{'line-color':f,'line-width':W(...w),'line-opacity':['case',isT,.6,1]}});
  L.push(
    {id:'boundary-county',type:'line',source:'h','source-layer':'boundary',filter:['<=',['to-number',['get','admin_level']],4],
      paint:{'line-color':C.bnd,'line-width':W(7,1,12,2,16,3),'line-dasharray':[4,2],'line-opacity':.8}},
    // etichete
    {id:'water-name',type:'symbol',source:'h','source-layer':'water_name',minzoom:13,
      layout:{'text-field':NAME,'text-font':I,'text-size':12,'text-max-width':8},paint:{'text-color':C.wtxt,'text-halo-color':C.halo,'text-halo-width':1.4}},
    {id:'waterway-name',type:'symbol',source:'h','source-layer':'waterway',filter:cls('river','canal'),minzoom:12,
      layout:{'text-field':NAME,'text-font':I,'text-size':12,'symbol-placement':'line','symbol-spacing':400},paint:{'text-color':C.wtxt,'text-halo-color':C.halo,'text-halo-width':1.4}},
    {id:'housenumber',type:'symbol',source:'h','source-layer':'housenumber',minzoom:17,
      layout:{'text-field':['get','housenumber'],'text-font':R,'text-size':11,'text-padding':2},paint:{'text-color':C.hn,'text-halo-color':C.halo,'text-halo-width':1}},
    {id:'road-name-minor',type:'symbol',source:'h','source-layer':'transportation_name',filter:cls('minor','service','tertiary','track','path'),minzoom:14,
      layout:{'text-field':NAME,'text-font':R,'text-size':['interpolate',['linear'],['zoom'],14,10.5,17,13],'symbol-placement':'line','text-max-angle':30,'symbol-spacing':300},
      paint:{'text-color':C.txt,'text-halo-color':C.halo,'text-halo-width':1.6}},
    {id:'road-name-major',type:'symbol',source:'h','source-layer':'transportation_name',filter:cls('motorway','trunk','primary','secondary'),minzoom:12,
      layout:{'text-field':NAME,'text-font':M,'text-size':['interpolate',['linear'],['zoom'],12,10.5,17,14],'symbol-placement':'line','text-max-angle':30,'symbol-spacing':350},
      paint:{'text-color':C.txt,'text-halo-color':C.halo,'text-halo-width':1.8}},
    {id:'poi',type:'symbol',source:'h','source-layer':'poi',minzoom:15,
      layout:{'text-field':NAME,'text-font':I,'text-size':11,'text-max-width':9,'text-padding':4,'symbol-sort-key':['get','rank']},
      paint:{'text-color':C.poi,'text-halo-color':C.halo,'text-halo-width':1.4}},
    {id:'place-suburb',type:'symbol',source:'h','source-layer':'place',filter:cls('suburb','quarter','neighbourhood'),minzoom:12,maxzoom:16,
      layout:{'text-field':NAME,'text-font':M,'text-size':['interpolate',['linear'],['zoom'],12,10,15,13],'text-transform':'uppercase','text-letter-spacing':.08,'text-max-width':8},
      paint:{'text-color':C.sub,'text-halo-color':C.halo,'text-halo-width':1.6}},
    {id:'place-village',type:'symbol',source:'h','source-layer':'place',filter:cls('village','hamlet'),minzoom:10,maxzoom:17,
      layout:{'text-field':NAME,'text-font':M,'text-size':['interpolate',['linear'],['zoom'],10,11,14,15],'text-max-width':8},
      paint:{'text-color':C.vil,'text-halo-color':C.halo,'text-halo-width':1.8}},
    {id:'place-town',type:'symbol',source:'h','source-layer':'place',filter:cls('town'),minzoom:8,maxzoom:16,
      layout:{'text-field':NAME,'text-font':M,'text-size':['interpolate',['linear'],['zoom'],8,12,12,16,15,19],'text-max-width':8},
      paint:{'text-color':C.city,'text-halo-color':C.halo,'text-halo-width':2}},
    {id:'place-city',type:'symbol',source:'h','source-layer':'place',filter:cls('city'),minzoom:7,maxzoom:15,
      layout:{'text-field':NAME,'text-font':M,'text-size':['interpolate',['linear'],['zoom'],7,14,11,19,14,23],'text-max-width':8},
      paint:{'text-color':C.city,'text-halo-color':C.halo,'text-halo-width':2}}
  );
  return {version:8,glyphs,sources:{h:{type:'vector',url:src,attribution:'© OpenStreetMap'}},layers:L};
}
