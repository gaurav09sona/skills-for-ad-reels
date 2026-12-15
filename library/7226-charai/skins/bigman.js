// skins/bigman.js - a fat man. Numbers only: extends the mannequin.
(function (g) { (g.CharSkins = g.CharSkins || {}).bigman = { name: 'bigman', extends: 'mannequin',
  build: { heads: 5.6, belly: 0.55, chest: 1.05, waist: 1.02, hips: 0.98, seat: 0.1, arm: 0.17, leg: 0.3, neck: 0.15, headWidth: 0.9 }, motion: { weight: 0.9, energy: 0.35 }, palette: { suit: '#5c7fa8', suitShade: '#46638a', hair: '#3b2c25' }, }; })(typeof self !== 'undefined' ? self : this);
