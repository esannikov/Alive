// Translate the authored reading timeline into scroll positions for the arrow controls.
window.comicReadingStops = (() => {
  function sceneMarks(scene, lite, last) {
    const marks = [0];
    const until = scene.captionsUntil ?? (lite ? 1 : .97);
    if (lite) marks.push(.01);
    scene.beats.forEach((_, i) => {
      const at = scene.beatAt?.[i] ?? (lite ? .06 + i * .72 / scene.beats.length : .02 + i * .76 / scene.beats.length);
      if (at < until || (!lite && last)) marks.push(at);
    });
    if (lite || !last) marks.push(until);
    for (const bubble of scene.bubbles || []) marks.push(bubble[3], bubble[4]);
    // Land on the revealed illustration once its authored dissolve is complete.
    if (scene.cutaway) marks.push(scene.cutaway.fade[1]);
    if (scene.lead) marks.push(scene.lead.to);
    for (const layer of [scene.insert, scene.insert2]) {
      if (layer) marks.push(layer.from + layer.fade, layer.to);
    }
    const alt = scene.alt || scene.slide || scene.expression;
    if (alt && !alt.draft) {
      if (alt.wipe) marks.push(alt.to);
      else marks.push(alt.from + (alt.fade ?? .06), alt.to);
    }
    if (!lite) {
      if (scene.panels && !matchMedia('(prefers-reduced-motion: reduce)').matches) marks.push(scene.panels.w[0] + .07, scene.panels.w[1]);
      for (const cue of scene.sfx || []) marks.push(cue[3] + (cue[4] - cue[3]) * .18, cue[4]);
      for (const [kind, from, to] of scene.ev || []) {
        if (kind === 'lawEcho') marks.push(from + (to - from) * .2, to);
      }
    }
    return [...new Set(marks.filter(p => p >= 0 && p < 1))].sort((a, b) => a - b);
  }

  function nextPosition(sections, scenes, lite, direction) {
    const stops = [0];
    for (const section of sections) {
      const top = section.el.offsetTop, height = section.el.offsetHeight;
      // A pixel inside each state handles inclusive bubble end times and fractional layout.
      const add = p => stops.push(top + Math.floor(height * p) + 1);
      if (section.kind === 'scene') {
        const i = section.i;
        for (const mark of sceneMarks(scenes[i], lite, i === scenes.length - 1)) add(mark * (lite ? .79 : 1));
        if (lite && scenes[i + 1]?.intertitle) add(.9);
      } else if (section.kind === 'bridge') {
        if (scenes[section.i + 1]?.intertitle) add(.17);
        if (section.map) add(.52);
      } else if (!lite && section.kind === 'cover') {
        for (const mark of [.42, .51, .61, .71, .81]) add(mark);
      }
    }
    const end = document.documentElement.scrollHeight - innerHeight;
    stops.push(end);
    return direction > 0 ? stops.find(y => y > scrollY + .6) ?? end
                         : stops.reverse().find(y => y < scrollY - .6) ?? 0;
  }
  return nextPosition;
})();
