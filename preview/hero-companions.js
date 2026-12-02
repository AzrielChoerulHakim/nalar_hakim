/* Original insect artwork, stage-local on all screens; no perpetual animation. */
(() => {
  'use strict';
  const scene = document.querySelector('.nh-landing .scale-scene');
  if (!scene) return;
  const root = document.documentElement;
  const wing = `<path d="M48 51L40 31L27 15Q17 8 8 11L7 26L17 43L31 54L48 57Z" fill="#B28A47" stroke="#263F35" stroke-width="1.5" stroke-linejoin="round"/>
    <path d="M8 11L27 15L34 29L18 25L7 26Z" fill="#E9DFC9" stroke="#263F35" stroke-width="1.2" stroke-linejoin="round"/>
    <path d="M18 25L34 29L48 51L31 54L17 43Z" fill="#A6533D" stroke="#263F35" stroke-width="1.2" stroke-linejoin="round"/>
    <path d="M48 54L32 53L20 58Q15 62 19 68L30 77L40 72L47 60Z" fill="#E9DFC9" stroke="#263F35" stroke-width="1.5" stroke-linejoin="round"/>
    <path d="M32 53L31 65L40 72L47 60L48 54Z" fill="#263F35"/>
    <path d="M20 58L31 65L30 77L19 68Q15 62 20 58Z" fill="#B28A47" stroke="#263F35" stroke-width="1.2" stroke-linejoin="round"/>`;
  const antenna = `<path d="M48 39L44 24L35 9" fill="none" stroke="#263F35" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
    <g class="butterfly-glow"><path d="M34 6.5L37 8.5L35.5 12L32.5 10Z" fill="#B28A47" stroke="#263F35" stroke-width=".8" stroke-linejoin="round"/></g>`;
  const art = `<svg viewBox="0 0 100 96" aria-hidden="true" focusable="false">
    <g class="butterfly-body">
      <g class="butterfly-wing butterfly-left">${wing}</g>
      <g class="butterfly-wing butterfly-right"><g transform="translate(100 0) scale(-1 1)">${wing}</g></g>
      <g fill="none" stroke="#263F35" stroke-width="1" stroke-linecap="round"><path d="M48 47L43 51L41 59M52 47L57 51L59 59M48 53L43 61L44 72M52 53L57 61L56 72M48 58L46 73L44 86M52 58L54 73L56 86"/></g>
      <g class="butterfly-antenna butterfly-antenna-left">${antenna}</g>
      <g class="butterfly-antenna butterfly-antenna-right"><g transform="translate(100 0) scale(-1 1)">${antenna}</g></g>
      <path d="M46.7 52L46 66L50 80L54 66L53.3 52Z" fill="#252B28" stroke="#E9DFC9" stroke-width=".7" stroke-linejoin="round"/>
      <path d="M50 54L53.3 52L54 66L50 80Z" fill="#B28A47"/>
      <path d="M47 40L53 40L54.4 49L50 56L45.6 49Z" fill="#263F35" stroke="#E9DFC9" stroke-width=".8" stroke-linejoin="round"/>
      <path d="M50 42L52 48L50 52" fill="none" stroke="#B28A47" stroke-width="1.3"/>
      <path d="M47 37L50 35.6L53 37L53 40L50 42.4L47 40Z" fill="#252B28" stroke="#E9DFC9" stroke-width=".65" stroke-linejoin="round"/>
    </g>
  </svg>`;
  function fireflyArt(index) {
    const glow = `nh-firefly-glow-${index}`;
    return `<svg viewBox="0 0 64 64" aria-hidden="true" focusable="false"><defs>
      <radialGradient id="${glow}"><stop stop-color="#E9F5A4" stop-opacity=".7"/><stop offset=".25" stop-color="#D8E78A" stop-opacity=".3"/><stop offset=".55" stop-color="#CFD578" stop-opacity=".1"/><stop offset="1" stop-color="#D6E69B" stop-opacity="0"/></radialGradient>
      </defs><g class="firefly-body"><g class="firefly-lantern"><circle cx="32" cy="39" r="24" fill="url(#${glow})"/></g>
      <g class="firefly-wing firefly-wing-left"><path d="M30 29L22 23L16 25L18 32L25 37L30 37Z" fill="#E9DFC9" fill-opacity=".38" stroke="#E9DFC9" stroke-opacity=".6" stroke-width=".65" stroke-linejoin="round"/><path d="M16 25L25 29L30 37L25 37L18 32Z" fill="#B28A47" fill-opacity=".4"/></g>
      <g class="firefly-wing firefly-wing-right"><path d="M34 29L42 23L48 25L46 32L39 37L34 37Z" fill="#E9DFC9" fill-opacity=".38" stroke="#E9DFC9" stroke-opacity=".6" stroke-width=".65" stroke-linejoin="round"/><path d="M48 25L39 29L34 37L39 37L46 32Z" fill="#B28A47" fill-opacity=".4"/></g>
      <path d="M30 27L27 22L25 17M34 27L37 22L39 17M30 32L26 35L25 39M34 32L38 35L39 39M30 36L27 40M34 36L37 40" fill="none" stroke="#B28A47" stroke-width=".75" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M30 28L34 28L35.3 35L33 42L30 41L28.7 35Z" fill="#263F35" stroke="#E9DFC9" stroke-width=".55" stroke-linejoin="round"/>
      <path d="M32 29L34 28L35.3 35L32 38Z" fill="#B28A47"/>
      <g class="firefly-lantern"><path d="M29 37L32 36L35 37L34.5 40.5Q32 43 29.5 40.5Z" fill="#E1EB8C"/><path d="M30.3 38L32 37.5L33.7 38.5L33 40.5L31 41L30.3 39.5Z" fill="#FFF6B7"/></g>
      <path d="M29 27L32 25.5L35 27L34.5 31L32 32.5L29.5 31Z" fill="#A6533D" stroke="#E9DFC9" stroke-width=".55" stroke-linejoin="round"/>
      <path d="M29.6 25.6L30.4 23.6L33.6 23.6L34.4 25.6L32 27.6Z" fill="#252B28" stroke="#E9DFC9" stroke-width=".45" stroke-linejoin="round"/>
      </g></svg>`;
  }

  const layer = document.createElement('div');
  layer.className = 'nh-gallery-companions';
  layer.setAttribute('aria-hidden','true');
  scene.append(layer);
  let theme;
  function render() {
    const next = root.dataset.theme === 'dark' ? 'dark' : 'light';
    if (next === theme) return;
    theme = next;
    const dark = theme === 'dark', positions = [[24,27],[73,34],[59,76]], visitors = [];
    for (let i=0; i<(dark?3:1); i++) {
      const node = document.createElement('span');
      node.className = 'nh-gallery-visitor ' + (dark?'nh-gallery-firefly':'nh-gallery-butterfly');
      if (dark) {
        node.style.setProperty('--visitor-x',positions[i][0]+'%');
        node.style.setProperty('--visitor-y',positions[i][1]+'%');
        node.style.setProperty('--visitor-delay',(i*.28)+'s');
      }
      node.innerHTML = dark ? fireflyArt(i) : art;
      visitors.push(node);
    }
    layer.replaceChildren(...visitors);
  }
  render();
  if (window.MutationObserver) new MutationObserver(render).observe(root,{attributes:true,attributeFilter:['data-theme']});
})();
