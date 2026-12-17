// BNY PC yig'ilishi: rough cut v1 (diktor bilan). After Effects 2027.
(function () {
  var D = "/Users/alauddin/AgentOfis/bny_pilot002/";
  var LOG = [];
  function L(s) { LOG.push(s); }
  try {
    app.beginSuppressDialogs();
    app.newProject();
    var P = app.project;
    function seq(path) {
      var io = new ImportOptions(new File(path)); io.sequence = true; io.forceAlphabetical = true;
      var it = P.importFile(io); it.mainSource.conformFrameRate = 30; return it;
    }
    function still(path) { var io = new ImportOptions(new File(path)); io.sequence = false; return P.importFile(io); }
    var V2 = seq(D + "pilot4k_v2/f_0001.png"), V1 = seq(D + "pilot4k/f_0001.png");
    var HERO = still(D + "renders/hero_4k_v1.png"), F1 = still(D + "ae/still_v2_0001.png");
    var AUD = still(D + "ae/diktor_v1_davronbek.mp3");
    L("v2 dur " + V2.duration + " v1 dur " + V1.duration);
    var T = [0, 4.74, 13.90, 26.64, 34.83, 44.17, 52.86, 57.11, 64.61, 72.54, 85.21, 91.9];
    var comp = P.items.addComp("BNY_PC_master_4k", 3840, 2160, 1, T[11], 30);
    comp.frameBlending = true;
    function clip(item, f0, f1, t0, playDur, t1, drift) {
      var ly = comp.layers.add(item);
      ly.timeRemapEnabled = true;
      var tr = ly.property("ADBE Time Remapping");
      tr.setValueAtTime(t0, (f0 - 1) / 30);
      tr.setValueAtTime(t0 + playDur, (f1 - 1) / 30);
      for (var k = tr.numKeys; k >= 1; k--) { var kt = tr.keyTime(k); if (Math.abs(kt - t0) > 0.001 && Math.abs(kt - (t0 + playDur)) > 0.001) tr.removeKey(k); }
      ly.startTime = 0; ly.inPoint = t0; ly.outPoint = t1;
      ly.frameBlendingType = FrameBlendingType.PIXEL_MOTION;
      if (drift) { var sc = ly.property("ADBE Transform Group").property("ADBE Scale"); sc.setValueAtTime(t0, [100, 100]); sc.setValueAtTime(t1, [100 + drift, 100 + drift]); }
      return ly;
    }
    function zoom(item, t0, t1, tx, ty, s0, s1) {
      var ly = comp.layers.add(item); ly.inPoint = t0; ly.outPoint = t1;
      var tg = ly.property("ADBE Transform Group");
      tg.property("ADBE Anchor Point").setValue([tx, ty]);
      function pos(s) { var k = (s - 100) / Math.max(1, Math.max(s0, s1) - 100); return [tx + (1920 - tx) * k, ty + (1080 - ty) * k]; }
      var p = tg.property("ADBE Position"), sc = tg.property("ADBE Scale");
      p.setValueAtTime(t0, pos(s0)); p.setValueAtTime(t1, pos(s1));
      sc.setValueAtTime(t0, [s0, s0]); sc.setValueAtTime(t1, [s1, s1]);
      return ly;
    }
    // 0 ochilish
    clip(V2, 1, 60, T[0], T[1] - T[0], T[1], 0);
    // 1 ona plata: hero kadrda plataga yaqinlashish
    zoom(HERO, T[1], T[2], 2150, 1050, 100, 165);
    // 2 CPU: v2 burchak + v1 burchak + ushlab turish
    clip(V2, 61, 120, T[2], 5.0, T[2] + 5.0, 0);
    clip(V1, 61, 120, T[2] + 5.0, 5.0, T[3], 3);
    // 3 RAM
    clip(V2, 121, 180, T[3], 4.1, T[3] + 4.1, 0);
    clip(V1, 121, 180, T[3] + 4.1, T[4] - T[3] - 4.1, T[4], 0);
    // 4 SSD
    clip(V2, 181, 225, T[4], 4.6, T[4] + 4.6, 0);
    clip(V1, 181, 225, T[4] + 4.6, 4.2, T[5], 3);
    // 5 kuler
    clip(V2, 226, 285, T[5], 4.4, T[5] + 4.4, 0);
    clip(V1, 226, 285, T[5] + 4.4, T[6] - T[5] - 4.4, T[6], 0);
    // 6 plata korpusga: hero kadrda uzoqlashish
    zoom(HERO, T[6], T[7], 2150, 1050, 165, 105);
    // 7 PSU: birinchi kadrda PSU'ga yaqinlashish
    zoom(F1, T[7], T[8], 1560, 1790, 100, 230);
    // 8 GPU
    clip(V2, 286, 339, T[8], 3.9, T[8] + 3.9, 0);
    clip(V1, 286, 390, T[8] + 3.9, T[9] - T[8] - 3.9, T[9], 0);
    // 9 kabellar
    zoom(HERO, T[9], T[9] + 7.0, 2480, 920, 120, 190);
    clip(V1, 340, 390, T[9] + 7.0, T[10] - T[9] - 7.0, T[10], 0);
    // 10 yakun
    clip(V2, 330, 390, T[10], T[11] - T[10], T[11], 0);
    // matnlar
    function overlay(path, t0, t1) {
      var ly = comp.layers.add(still(path)); ly.inPoint = t0; ly.outPoint = t1;
      var op = ly.property("ADBE Transform Group").property("ADBE Opacity");
      op.setValueAtTime(t0, 0); op.setValueAtTime(t0 + 0.4, 100); op.setValueAtTime(t1 - 0.4, 100); op.setValueAtTime(t1, 0);
      var p = ly.property("ADBE Transform Group").property("ADBE Position");
      p.setValueAtTime(t0, [1920, 1110]); p.setValueAtTime(t0 + 0.5, [1920, 1080]);
      return ly;
    }
    overlay(D + "ae/title.png", 0.3, T[1] - 0.1);
    for (var i = 1; i <= 9; i++) { var n = (i < 10 ? "0" : "") + i; overlay(D + "ae/cap_" + n + ".png", T[i] + 0.3, Math.min(T[i + 1] - 0.2, T[i] + 6.5)); }
    overlay(D + "ae/end.png", T[10] + 2.6, T[11]);
    // umumiy fade in/out
    var bl = comp.layers.addSolid([0, 0, 0], "fade", 3840, 2160, 1, T[11]);
    var bo = bl.property("ADBE Transform Group").property("ADBE Opacity");
    bo.setValueAtTime(0, 100); bo.setValueAtTime(0.5, 0); bo.setValueAtTime(T[11] - 0.6, 0); bo.setValueAtTime(T[11], 100);
    var al = comp.layers.add(AUD); al.startTime = 0;
    // 1080p chiqish kompozitsiyasi
    var out = P.items.addComp("BNY_PC_roughcut_1080", 1920, 1080, 1, T[11], 30);
    var ml = out.layers.add(comp); ml.property("ADBE Transform Group").property("ADBE Scale").setValue([50, 50]);
    var rq = P.renderQueue.items.add(out), om = rq.outputModule(1);
    var tpl = om.templates, pick = null;
    L("templates: " + tpl.join(" | "));
    for (var j = 0; j < tpl.length; j++) if (tpl[j].indexOf("H.264") === 0 && tpl[j].indexOf("40") > 0) pick = tpl[j];
    if (!pick) for (var j = 0; j < tpl.length; j++) if (tpl[j].indexOf("H.264") === 0) { pick = tpl[j]; break; }
    if (pick) om.applyTemplate(pick);
    L("picked: " + pick);
    om.file = new File(D + "master/bny_pc_roughcut_v1" + (pick ? ".mp4" : ".mov"));
    L("OK layers " + comp.numLayers);
    comp.comment = "BNYLOG[" + LOG.join(" ## ") + "]BNYEND";
    P.save(new File(D + "ae/bny_pc_roughcut_v1.aep"));
  } catch (e) {
    try { var ec = app.project.items.addComp("BNYERR", 16, 16, 1, 1, 30); ec.comment = "BNYLOG[ERROR " + e.toString() + " line " + e.line + " ## " + LOG.join(" ## ") + "]BNYEND"; app.project.save(new File(D + "ae/bny_pc_error.aep")); } catch (e2) {}
  }
  app.endSuppressDialogs(false);
})();
