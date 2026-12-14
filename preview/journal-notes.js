/* Living Journal: progressive enhancement of existing source anchors.
   No new content, storage, admin data, remote requests or animation. */
(() => {
  'use strict';
  const init = () => {
    if (document.documentElement.dataset.surface !== 'journal') return;
    const article = document.querySelector('main.single-main article.article-layout');
    const body = article?.querySelector('.article-content');
    const refs = body?.querySelector('.article-references');
    if (!body || !refs) return;
    const markers = [...body.querySelectorAll('sup a[href^="#rujukan-"]')].filter(a => {
      const id = a.getAttribute('href').slice(1);
      return /^rujukan-[\w-]+$/.test(id) && refs.contains(document.getElementById(id)) && a.closest('p')?.parentElement === body;
    });
    if (!markers.length) return;
    const note = document.createElement('aside');
    note.className = 'nh-inline-source';
    note.id = 'nh-inline-source';
    note.hidden = true;
    note.setAttribute('aria-label','Catatan rujukan');
    const head = document.createElement('div');
    head.className = 'nh-inline-source-head';
    const label = document.createElement('span');
    const close = document.createElement('button');
    close.type = 'button';
    close.textContent = 'Tutup';
    close.setAttribute('aria-label','Tutup catatan rujukan');
    head.append(label,close);
    const title = document.createElement('a');
    title.className = 'nh-inline-source-title';
    const detail = document.createElement('p');
    const full = document.createElement('a');
    full.className = 'nh-inline-source-full';
    full.textContent = 'Lihat di daftar rujukan';
    note.append(head,title,detail,full);
    let current = null;
    function dismiss(restore) {
      if (!current) return;
      const marker = current;
      marker.setAttribute('aria-expanded','false');
      current = null;
      note.hidden = true;
      if (restore) marker.focus({preventScroll:false});
    }
    close.addEventListener('click', () => dismiss(true));
    note.addEventListener('keydown', event => {
      if (event.key === 'Escape') {event.preventDefault();dismiss(true);}
    });
    full.addEventListener('click', () => dismiss(false));
    markers.forEach(marker => {
      marker.setAttribute('aria-expanded','false');
      marker.setAttribute('aria-controls',note.id);
      marker.addEventListener('click',event => {
        if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        const id = marker.getAttribute('href').slice(1);
        const ref = document.getElementById(id);
        const original = ref?.querySelector('a[href]:not(.reference-return)');
        const paragraph = marker.closest('p');
        if (!original || !paragraph || !refs.contains(ref)) return;
        let url;
        try {url = new URL(original.getAttribute('href'),document.baseURI);}
        catch {return;}
        if (!['http:','https:'].includes(url.protocol)) return;
        event.preventDefault();
        if (current === marker) {dismiss(true);return;}
        dismiss(false);
        label.textContent = 'Rujukan ' + marker.textContent.trim().replace(/^\[|\]$/g,'');
        title.textContent = original.textContent.trim();
        title.href = url.href;
        title.target = '_blank';
        title.rel = 'noopener noreferrer';
        detail.textContent = [...ref.querySelectorAll('p')].map(p => p.textContent.trim()).filter(Boolean).join(' ');
        detail.hidden = !detail.textContent;
        full.href = '#' + id;
        paragraph.after(note);
        note.hidden = false;
        current = marker;
        marker.setAttribute('aria-expanded','true');
        close.focus({preventScroll:true});
        // Bring the note's beginning into reach, without jumping to the bibliography.
        const box = head.getBoundingClientRect();
        if (box.bottom > innerHeight || box.top < 0) head.scrollIntoView({block:'nearest',behavior:'instant'});
      });
    });
    // A single, in-flow note is reused; no cloned anchors, external content or duplicate IDs.
    body.append(note);
    document.addEventListener('keydown',event => {
      if (event.key === 'Escape' && current && !event.defaultPrevented) {event.preventDefault();dismiss(true);}
    });
    // Keep the source list's original links functional and the note closed on history jumps.
    window.addEventListener('hashchange',() => dismiss(false));
    // Highlight the actual section, without animating or pinning manuscript text.
    const links = [...article.querySelectorAll('.article-toc a[href^="#"]')].map(link => ({
      link, heading:document.getElementById(link.getAttribute('href').slice(1))
    })).filter(item => item.heading && body.contains(item.heading));
    if (!links.length) return;
    let frame = 0, active = null;
    function update() {
      frame = 0;
      const line = Math.min(140, innerHeight * .24);
      let next = null;
      if (refs.getBoundingClientRect().top > line) {
        for (const item of links) {
          if (item.heading.getBoundingClientRect().top <= line) next = item.link;
          else break;
        }
      }
      if (next === active) return;
      active?.removeAttribute('aria-current');
      active = next;
      active?.setAttribute('aria-current','location');
    }
    const schedule = () => {if (!frame) frame = requestAnimationFrame(update);};
    window.addEventListener('scroll',schedule,{passive:true});
    window.addEventListener('resize',schedule,{passive:true});
    window.addEventListener('pageshow',schedule);
    document.fonts?.ready.then(schedule);
    if (typeof ResizeObserver === 'function') new ResizeObserver(schedule).observe(body);
    schedule();
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded',init,{once:true});
  else init();
})();
