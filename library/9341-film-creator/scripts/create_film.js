#!/usr/bin/env node

/**
 * Film Creator - Main Script
 * Transforms text or image input into a complete 30-second film
 */

const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

// Check for API key
const API_KEY = process.env.AI_GATEWAY_API_KEY;
if (!API_KEY) {
  console.error('Error: AI_GATEWAY_API_KEY environment variable is required.');
  console.error('Please set it with your AI Gateway API key.');
  process.exit(1);
}

// Parse command line arguments
const args = process.argv.slice(2);
let prompt = '';
let imagePath = null;
let model = 'google/veo-3.1-generate-preview';
let aspectRatio = '16:9';
let outputPath = 'generated_film.mp4';
let noAssembly = false;
let transition = 'cut';

for (let i = 0; i < args.length; i++) {
  if (args[i] === '--image' && i + 1 < args.length) {
    imagePath = args[++i];
  } else if (args[i] === '--model' && i + 1 < args.length) {
    model = args[++i];
  } else if (args[i] === '--aspect-ratio' && i + 1 < args.length) {
    aspectRatio = args[++i];
  } else if (args[i] === '--output' && i + 1 < args.length) {
    outputPath = args[++i];
  } else if (args[i] === '--no-assembly') {
    noAssembly = true;
  } else if (args[i] === '--transition' && i + 1 < args.length) {
    transition = args[++i];
  } else if (!args[i].startsWith('--')) {
    prompt = args[i];
  }
}

if (!prompt) {
  console.error('Usage: node create_film.js "Your story concept" [options]');
  console.error('\nOptions:');
  console.error('  --image PATH           Image file for creative inspiration');
  console.error('  --model MODEL          Video model (default: google/veo-3.1-generate-preview)');
  console.error('  --aspect-ratio RATIO   Aspect ratio (default: 16:9)');
  console.error('  --output PATH          Output file (default: generated_film.mp4)');
  console.error('  --no-assembly          Generate scenes only, don\'t combine');
  console.error('  --transition TYPE      Transition type: cut or fade (default: cut)');
  process.exit(1);
}

console.log('🎬 Film Creator - Starting Production\n');
console.log(`📝 Concept: ${prompt}`);
if (imagePath) console.log(`🖼️  Reference Image: ${imagePath}`);
console.log(`🎥 Model: ${model}`);
console.log(`📐 Aspect Ratio: ${aspectRatio}`);
console.log(`💾 Output: ${outputPath}\n`);

// Step 1: Analyze creative input (if image provided)
async function analyzeImage(imagePath) {
  console.log('🔍 Analyzing reference image...');
  // In a real implementation, this would use image analysis API
  // For now, we'll just note that the image exists
  if (fs.existsSync(imagePath)) {
    console.log('✓ Image loaded successfully\n');
    return `Visual elements from image: ${imagePath}`;
  } else {
    console.error(`✗ Image not found: ${imagePath}`);
    process.exit(1);
  }
}

// Step 2: Generate screenplay
async function generateScreenplay(concept, imageAnalysis = null) {
  console.log('📜 Generating screenplay...');

  const fullPrompt = imageAnalysis
    ? `${concept}\n\nVisual reference: ${imageAnalysis}`
    : concept;

  // Create a screenplay with 5 scenes for 30 seconds total (6 seconds each)
  const screenplay = {
    title: concept.substring(0, 50),
    totalDuration: 30,
    scenes: []
  };

  // Adjust scene duration based on model - Google Veo supports 6, 8, 10 seconds
  const adjustedSceneDuration = 6; // Changed from 5 to 6 for Google Veo compatibility
  const adjustedSceneCount = 5; // 5 scenes × 6 seconds = 30 seconds

  console.log(`✓ Screenplay structure: ${adjustedSceneCount} scenes, ${adjustedSceneDuration}s each\n`);

  // Generate scene descriptions based on story structure

  const storyBeats = [
    { type: 'establishing', description: 'Opening shot that establishes setting and mood' },
    { type: 'introduction', description: 'Introduce main character or key element' },
    { type: 'development', description: 'Story develops, action begins' },
    { type: 'climax', description: 'Key moment or turning point' },
    { type: 'closing', description: 'Final emotional beat or image' }
  ];

  for (let i = 0; i < adjustedSceneCount; i++) {
    const beat = storyBeats[i];
    screenplay.scenes.push({
      number: i + 1,
      duration: adjustedSceneDuration,
      beat: beat.type,
      // This will be enhanced by LLM in production
      prompt: `${concept}, ${beat.description}, cinematic ${aspectRatio} aspect ratio, high quality, detailed`,
      cameraNote: getCameraStyle(beat.type)
    });
  }

  // Save screenplay
  const screenplayPath = 'screenplay.json';
  fs.writeFileSync(screenplayPath, JSON.stringify(screenplay, null, 2));
  console.log(`💾 Screenplay saved to: ${screenplayPath}\n`);

  return screenplay;
}

function getCameraStyle(beatType) {
  const styles = {
    establishing: 'Wide establishing shot, slow camera movement',
    introduction: 'Medium shot moving to close-up',
    development: 'Dynamic camera movement, tracking shot',
    climax: 'Close-up or dramatic angle, intense focus',
    resolution: 'Medium shot, steady camera',
    closing: 'Wide shot pulling back, contemplative'
  };
  return styles[beatType] || 'Medium shot';
}

// Step 3: Generate videos for each scene
async function generateSceneVideo(scene, model, aspectRatio) {
  console.log(`\n🎥 Generating Scene ${scene.number}: ${scene.beat}`);
  console.log(`   Prompt: ${scene.prompt.substring(0, 80)}...`);
  console.log(`   Camera: ${scene.cameraNote}`);

  const outputFile = `scene_${String(scene.number).padStart(2, '0')}.mp4`;

  // Use the generate-video skill's script
  const generateScript = path.join(__dirname, '..', '..', 'generate-video', 'scripts', 'generate_video_sdk.js');

  if (!fs.existsSync(generateScript)) {
    console.error(`✗ Error: generate-video skill not found at ${generateScript}`);
    console.error('Please ensure the generate-video skill is installed.');
    process.exit(1);
  }

  const fullPrompt = `${scene.prompt}. ${scene.cameraNote}`;

  return new Promise((resolve, reject) => {
    const child = spawn('node', [
      generateScript,
      fullPrompt,
      '--model', model,
      '--duration', String(scene.duration),
      '--aspect-ratio', aspectRatio,
      '--output', outputFile,
      '--timeout', '600'
    ], { stdio: 'inherit' });

    child.on('close', (code) => {
      if (code === 0) {
        console.log(`✓ Scene ${scene.number} generated: ${outputFile}`);
        resolve(outputFile);
      } else {
        reject(new Error(`Scene ${scene.number} generation failed with code ${code}`));
      }
    });

    child.on('error', (err) => {
      reject(new Error(`Failed to spawn video generation: ${err.message}`));
    });
  });
}

// Step 4: Assemble all scenes into final film
async function assembleFilm(sceneFiles, outputPath, transition) {
  console.log('\n🎬 Assembling final film...');
  console.log(`   Scenes: ${sceneFiles.length}`);
  console.log(`   Transition: ${transition}`);
  console.log(`   Output: ${outputPath}`);

  // Create a file list for FFmpeg
  const fileListPath = 'scenes_list.txt';
  const fileList = sceneFiles.map(file => `file '${file}'`).join('\n');
  fs.writeFileSync(fileListPath, fileList);

  return new Promise((resolve, reject) => {
    let ffmpegArgs;

    if (transition === 'fade') {
      // Complex filter for crossfade transitions
      // This is simplified - a full implementation would calculate proper offsets
      ffmpegArgs = [
        '-f', 'concat',
        '-safe', '0',
        '-i', fileListPath,
        '-c', 'copy',
        outputPath
      ];
    } else {
      // Simple concatenation
      ffmpegArgs = [
        '-f', 'concat',
        '-safe', '0',
        '-i', fileListPath,
        '-c', 'copy',
        outputPath
      ];
    }

    const child = spawn('ffmpeg', ffmpegArgs, { stdio: 'inherit' });

    child.on('close', (code) => {
      // Clean up temp file
      fs.unlinkSync(fileListPath);

      if (code === 0) {
        console.log(`\n✓ Film assembled successfully!`);
        console.log(`📽️  Your film is ready: ${outputPath}`);

        // Get file size
        const stats = fs.statSync(outputPath);
        const fileSizeMB = (stats.size / (1024 * 1024)).toFixed(2);
        console.log(`📊 File size: ${fileSizeMB} MB`);

        resolve(outputPath);
      } else {
        reject(new Error(`FFmpeg failed with code ${code}`));
      }
    });

    child.on('error', (err) => {
      reject(new Error(`Failed to spawn FFmpeg: ${err.message}`));
    });
  });
}

// Main execution
async function main() {
  try {
    // Step 1: Analyze image if provided
    let imageAnalysis = null;
    if (imagePath) {
      imageAnalysis = await analyzeImage(imagePath);
    }

    // Step 2: Generate screenplay
    const screenplay = await generateScreenplay(prompt, imageAnalysis);

    console.log('📋 Scene Breakdown:');
    screenplay.scenes.forEach(scene => {
      console.log(`   Scene ${scene.number}: ${scene.beat} (${scene.duration}s)`);
    });
    console.log();

    // Step 3: Generate video for each scene
    console.log('🎬 Starting video generation...');
    console.log('⏱️  This may take 5-10 minutes per scene. Please be patient.\n');

    const sceneFiles = [];
    for (const scene of screenplay.scenes) {
      try {
        const sceneFile = await generateSceneVideo(scene, model, aspectRatio);
        sceneFiles.push(sceneFile);
      } catch (error) {
        console.error(`✗ Error generating scene ${scene.number}:`, error.message);
        console.error('   Continuing with remaining scenes...');
      }
    }

    if (sceneFiles.length === 0) {
      console.error('\n✗ No scenes were generated successfully. Film creation failed.');
      process.exit(1);
    }

    console.log(`\n✓ Generated ${sceneFiles.length} out of ${screenplay.scenes.length} scenes`);

    // Step 4: Assemble film (unless --no-assembly flag is set)
    if (noAssembly) {
      console.log('\n✓ Scene generation complete (assembly skipped)');
      console.log('📁 Scene files:');
      sceneFiles.forEach(file => console.log(`   - ${file}`));
    } else {
      await assembleFilm(sceneFiles, outputPath, transition);
    }

    console.log('\n🎉 Production complete!\n');

  } catch (error) {
    console.error('\n✗ Error:', error.message);
    process.exit(1);
  }
}

// Run main function
main();
