// Arrows follow readable content and the illustration actually visible on top.
window.comicReadingStops = (() => {
  function readingGroups(scene, lite, last) {
    const events = [];
    const add = (start, end, text = false) => {
      start = Math.max(0, start); end = Math.min(1, end);
      if (end > start) events.push({start, end, text});
    };
    const captionTimes = scene.beats.map((_, i) =>
      scene.beatAt?.[i] ?? (lite ? .06 + i * .72 / scene.beats.length : .02 + i * .76 / scene.beats.length));
    const until = !lite && last ? 1 : scene.captionsUntil ?? (lite ? 1 : .97);
    captionTimes.forEach((at, i) => add(at, Math.min(captionTimes[i + 1] ?? 1, until), true));
    for (const bubble of scene.bubbles || []) add(bubble[3], bubble[4], true);

    const layers = [];
    const layer = (id, from, to) => layers.push({id, from, to});
    if (scene.lead) layer('lead', 0, scene.lead.to - scene.lead.fade / 2);
    for (const insert of [scene.insert2, scene.insert]) {
      if (insert) layer(insert.img, insert.from + insert.fade / 2, insert.to - insert.fade / 2);
    }
    if (scene.cutaway) {
      const cut = scene.cutaway, mid = (cut.fade[0] + cut.fade[1]) / 2;
      layer(cut.img, cut.first ? 0 : mid, cut.first ? mid : 1);
    }
    const alt = scene.alt || scene.slide || scene.expression;
    if (alt && !alt.draft) {
      const halfFade = (alt.fade ?? .06) / 2;
      layer(alt.img, alt.wipe ? alt.to : alt.from + halfFade, alt.wipe || alt.to >= 1 ? 1 : alt.to - halfFade);
    }
    const boundaries = [...new Set([0, 1, ...layers.flatMap(l => [l.from, l.to])])]
      .filter(v => v >= 0 && v <= 1).sort((a,b) => a-b);
    let picture, start = 0;
    for (let i = 0; i < boundaries.length - 1; i++) {
      const mid = (boundaries[i] + boundaries[i + 1]) / 2;
      const visible = layers.find(l => l.from <= mid && mid < l.to)?.id ?? scene.img;
      if (picture !== visible) {
        if (picture !== undefined) add(start, boundaries[i]);
        picture = visible; start = boundaries[i];
      }
    }
    add(start, 1);
    for (const [kind, from, to] of scene.ev || []) {
      if (!lite && kind === 'lawEcho') add(from + (to - from) * .2, to);
    }

    // Nearby changes share a click only if all of their content can be seen together.
    events.sort((a,b) => a.start-b.start);
    const groups = [];
    for (const event of events) {
      const previous = groups.at(-1);
      if (previous && event.start - previous.first <= .08 && event.start + .003 < previous.end) {
        previous.start = event.start;
        if (event.text) previous.textAt = event.start;
        previous.end = Math.min(previous.end, event.end);
      } else {
        groups.push({first:event.start, textAt:event.text ? event.start : null, ...event});
      }
    }
    return groups.map((group, i) => {
      const end = Math.min(group.end, groups[i + 1]?.first ?? 1);
      return {enter:group.textAt ?? group.start, land:group.start + Math.min(.035, (end-group.start)/2)};
    });
  }

  return function nextStop(sections, scenes, lite, direction, position = scrollY) {
    const stops = [{enter:0, top:0}];
    for (const section of sections) {
      const top = section.el.offsetTop, height = section.el.offsetHeight;
      const pixel = p => top + Math.floor(height*p) + 1;
      const add = (enter, land = enter, route = false) => stops.push({enter:pixel(enter), top:pixel(land), route});
      if (section.kind === 'scene') {
        const scale = lite ? .79 : 1;
        const i = section.i;
        for (const step of readingGroups(scenes[i], lite, i === scenes.length-1)) add(step.enter*scale, step.land*scale);
        if (lite && scenes[i+1]?.intertitle) add(.82,.9);
      } else if (section.kind === 'bridge') {
        if (scenes[section.i+1]?.intertitle) add(.025,.17);
        if (section.map) add(scenes[section.i+1]?.intertitle ? .31 : .15, .15 + .70*.86, true);
      } else if (!lite && section.kind === 'cover') {
        add(.33,.81);
      }
    }
    const end = document.documentElement.scrollHeight-innerHeight;
    stops.push({enter:end, top:end});
    // A manually scrolled reader may already see a group before its ideal resting position.
    // A partially drawn route still needs to reach its destination on the next press.
    const upcoming = stops.findIndex(s => (s.route && direction > 0 ? s.top : s.enter) > position+.6);
    if (direction > 0) return upcoming < 0 ? stops.at(-1) : stops[upcoming];
    return stops[Math.max(0, (upcoming < 0 ? stops.length : upcoming) - 2)];
  };
})();

window.comicStepMotion = (() => {
  let frame = 0, target = null;
  function cancel() {
    cancelAnimationFrame(frame);
    target = null;
  }
  for (const event of ['wheel', 'touchmove', 'resize', 'pagehide']) {
    window.addEventListener(event, cancel, {passive:true});
  }
  return {
    get position() { return target ?? scrollY; },
    cancel,
    move(to, instant, sync) {
      cancel();
      const from = scrollY;
      const write = y => { scrollTo({top:y, behavior:'instant'}); sync?.(); };
      if (instant || Math.abs(to-from) <= 1) { write(to); return; }
      target = to;
      const duration = Math.min(680, 220 + 130*Math.abs(to-from)/innerHeight);
      const start = performance.now();
      function tick(now) {
        const t = Math.max(0, Math.min(1, (now-start)/duration));
        write(from + (to-from)*t*t*(3-2*t));
        if (t < 1) frame = requestAnimationFrame(tick);
        else target = null;
      }
      frame = requestAnimationFrame(tick);
    }
  };
})();
