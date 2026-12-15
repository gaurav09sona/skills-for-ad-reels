#!/usr/bin/env node

/**
 * Generate Screenplay Only
 * Creates a detailed screenplay without video generation
 */

const fs = require('fs');

const args = process.argv.slice(2);
let prompt = '';
let outputPath = 'screenplay.txt';

for (let i = 0; i < args.length; i++) {
  if (args[i] === '--output' && i + 1 < args.length) {
    outputPath = args[++i];
  } else if (!args[i].startsWith('--')) {
    prompt = args[i];
  }
}

if (!prompt) {
  console.error('Usage: node generate_screenplay.js "Your story concept" [--output screenplay.txt]');
  process.exit(1);
}

console.log('📜 Generating screenplay...\n');
console.log(`Concept: ${prompt}\n`);

// Generate a detailed screenplay
const screenplay = `
========================================
        FILM SCREENPLAY
========================================

Title: ${prompt.substring(0, 50)}
Format: 30-second short film
Scenes: 6 (5 seconds each)

========================================

FADE IN:

SCENE 1 - ESTABLISHING SHOT (5 seconds)
INT./EXT. LOCATION - TIME

[Wide establishing shot]
${generateSceneDescription(prompt, 'establishing')}

Camera: Wide shot, slow push in
Duration: 5 seconds

---

SCENE 2 - INTRODUCTION (5 seconds)
INT./EXT. LOCATION - TIME

[Character/element introduction]
${generateSceneDescription(prompt, 'introduction')}

Camera: Medium shot transitioning to close-up
Duration: 5 seconds

---

SCENE 3 - DEVELOPMENT (5 seconds)
INT./EXT. LOCATION - TIME

[Action develops]
${generateSceneDescription(prompt, 'development')}

Camera: Dynamic tracking shot
Duration: 5 seconds

---

SCENE 4 - CLIMAX (5 seconds)
INT./EXT. LOCATION - TIME

[Key moment or turning point]
${generateSceneDescription(prompt, 'climax')}

Camera: Close-up, dramatic angle
Duration: 5 seconds

---

SCENE 5 - RESOLUTION (5 seconds)
INT./EXT. LOCATION - TIME

[Consequence or reaction]
${generateSceneDescription(prompt, 'resolution')}

Camera: Medium shot, steady
Duration: 5 seconds

---

SCENE 6 - CLOSING (5 seconds)
INT./EXT. LOCATION - TIME

[Final emotional beat]
${generateSceneDescription(prompt, 'closing')}

Camera: Wide shot, pulling back
Duration: 5 seconds

FADE OUT.

========================================
        END OF SCREENPLAY
========================================

Total Duration: 30 seconds
Format: Cinematic 16:9

Notes:
- Each scene is precisely timed to 5 seconds
- Camera movements should be smooth and purposeful
- Focus on visual storytelling over dialogue
- Maintain consistent lighting and color palette
- Consider transitions between scenes (cuts or fades)

========================================
`;

function generateSceneDescription(concept, beatType) {
  // This is a template - in production would use LLM
  const templates = {
    establishing: `Opening wide shot that establishes the world of the story. Based on the concept "${concept}", this scene sets the visual tone and mood. Consider lighting, color palette, and atmosphere that support the narrative.`,
    introduction: `Introduce the main character or key story element. This scene should make the audience care about what happens next. Show personality, motivation, or the central conflict.`,
    development: `The story progresses with action or movement. This is where things start to change or complications arise. Dynamic energy builds tension or interest.`,
    climax: `The pivotal moment - the emotional or narrative peak of the 30-second story. This is the scene viewers will remember. Make it visually striking and emotionally resonant.`,
    resolution: `Show the immediate consequence or reaction to the climax. This scene provides emotional release or realization. The character or situation has changed.`,
    closing: `Final image that provides closure and emotional punctuation. This should feel conclusive while possibly leaving room for imagination. Often mirrors or contrasts with the opening.`
  };
  return templates[beatType] || 'Scene description';
}

// Save screenplay
fs.writeFileSync(outputPath, screenplay);

console.log(`✓ Screenplay generated successfully!`);
console.log(`📄 Saved to: ${outputPath}\n`);
console.log('To generate video from this screenplay, use:');
console.log(`  node scripts/create_film.js "${prompt}"\n`);
