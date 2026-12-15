# Audio - Music and Sound Effects

## Loading Audio

All loading functions return `CF_Audio` (audio data resource).

### From Files

```cpp
CF_Audio cf_audio_load_ogg(const char* path);
CF_Audio cf_audio_load_wav(const char* path);
```

### From Memory

```cpp
CF_Audio cf_audio_load_ogg_from_memory(void* memory, int byte_count);
CF_Audio cf_audio_load_wav_from_memory(void* memory, int byte_count);
```

### Freeing Audio

```cpp
void cf_audio_destroy(CF_Audio audio);
```

## Playing Sounds

`cf_play_sound` always takes `CF_SoundParams`. Use `cf_sound_params_defaults()` for basic playback.

```cpp
CF_Sound cf_play_sound(CF_Audio audio_source, CF_SoundParams params);
```

### Basic Playback

```cpp
CF_Audio jump_sound = cf_audio_load_ogg("jump.ogg");

// Play with default settings
cf_play_sound(jump_sound, cf_sound_params_defaults());
```

### Playback with Options

```cpp
CF_SoundParams params = cf_sound_params_defaults();
params.volume = 0.5f;         // 0.0 to 1.0
params.pan = 0.0f;            // -1.0 (left) to 1.0 (right)
params.paused = false;        // Start paused?
params.looped = false;        // Loop the sound

CF_Sound playing = cf_play_sound(audio_source, params);
```

### Playing Music

Music has its own dedicated API for crossfading and looping:

```cpp
CF_Audio music = cf_audio_load_ogg("music.ogg");
cf_music_play(music, 0.0f);  // Second param is fade-in time
cf_music_set_loop(true);
```

## Sound Parameters

```cpp
typedef struct CF_SoundParams {
    float volume;     // 0.0 to 1.0 (default: 1.0)
    float pan;        // -1.0 to 1.0 (default: 0.0)
    bool paused;      // Start paused (default: false)
    bool looped;      // Loop the sound (default: false)
} CF_SoundParams;

CF_SoundParams cf_sound_params_defaults(void);
```

## Controlling Playing Sounds

The `CF_Sound` returned by `cf_play_sound` lets you control the playing instance:

```cpp
CF_Sound snd = cf_play_sound(audio, cf_sound_params_defaults());

// Adjust while playing
cf_sound_set_volume(snd, 0.5f);
cf_sound_set_pitch(snd, 1.2f);        // Speed up
cf_sound_set_is_paused(snd, true);    // Pause
cf_sound_set_is_looped(snd, true);    // Enable looping
cf_sound_stop(snd);                    // Stop completely

// Query state
bool active = cf_sound_is_active(snd);
bool paused = cf_sound_get_is_paused(snd);
float vol = cf_sound_get_volume(snd);
```

## Music API

```cpp
void cf_music_play(CF_Audio audio_source, float fade_in_time);
void cf_music_stop(float fade_out_time);
void cf_music_set_volume(float volume);
void cf_music_set_loop(bool true_to_loop);
void cf_music_pause();
void cf_music_resume();
void cf_music_switch_to(CF_Audio audio_source, float fade_out_time, float fade_in_time);
void cf_music_crossfade(CF_Audio audio_source, float cross_fade_time);
```

## Global Audio Settings

```cpp
void cf_audio_set_global_volume(float volume);   // All audio
void cf_audio_set_sound_volume(float volume);    // Sound effects only
void cf_audio_set_pan(float pan);                // Global stereo pan
void cf_audio_set_pause(bool true_for_paused);   // Pause all audio
```

## Common Patterns

### Sound Manager

```cpp
typedef struct SoundManager {
    CF_Audio jump;
    CF_Audio shoot;
    CF_Audio explosion;
    CF_Audio pickup;
    CF_Audio bgm;
} SoundManager;

SoundManager sounds;

void load_sounds() {
    sounds.jump = cf_audio_load_ogg("sounds/jump.ogg");
    sounds.shoot = cf_audio_load_ogg("sounds/shoot.ogg");
    sounds.explosion = cf_audio_load_ogg("sounds/explosion.ogg");
    sounds.pickup = cf_audio_load_wav("sounds/pickup.wav");
    sounds.bgm = cf_audio_load_ogg("music/bgm.ogg");
}

void play_jump() {
    cf_play_sound(sounds.jump, cf_sound_params_defaults());
}

void start_bgm() {
    cf_music_play(sounds.bgm, 1.0f);  // 1 second fade-in
    cf_music_set_loop(true);
    cf_music_set_volume(0.7f);
}
```

### Positional Audio (2D Panning)

```cpp
void play_sound_at(CF_Audio audio, CF_V2 source_pos, CF_V2 listener_pos) {
    CF_SoundParams params = cf_sound_params_defaults();

    // Calculate pan based on x distance
    float dx = source_pos.x - listener_pos.x;
    float pan = cf_clamp(dx / 400.0f, -1.0f, 1.0f);

    // Calculate volume falloff
    float dist = cf_distance(source_pos, listener_pos);
    float volume = cf_max(0.0f, 1.0f - (dist / 800.0f));

    params.pan = pan;
    params.volume = volume;

    cf_play_sound(audio, params);
}
```

### Menu Sounds

```cpp
CF_Audio hover_audio;
CF_Audio click_audio;

void on_button_hover() {
    CF_SoundParams params = cf_sound_params_defaults();
    params.volume = 0.3f;
    cf_play_sound(hover_audio, params);
}

void on_button_click() {
    cf_play_sound(click_audio, cf_sound_params_defaults());
}
```

### Mute Toggle

```cpp
bool audio_muted = false;
float saved_volume = 1.0f;

void toggle_mute() {
    audio_muted = !audio_muted;
    if (audio_muted) {
        cf_audio_set_global_volume(0.0f);
    } else {
        cf_audio_set_global_volume(saved_volume);
    }
}
```

## Audio Formats

| Format | Use Case | Notes |
|--------|----------|-------|
| OGG | Music, longer sounds | Compressed, good quality |
| WAV | Short sound effects | 16-bit PCM, instant playback |

Recommended sample rate: 44100hz

## Best Practices

1. **Load at startup** - Don't load audio during gameplay
2. **Use OGG for music** - Smaller file sizes
3. **Use WAV for SFX** - No decoding latency
4. **Store `CF_Audio`, not `CF_Sound`** - `CF_Audio` is the resource, `CF_Sound` is a playing instance
5. **Use music API for background tracks** - Built-in crossfading and looping
6. **Call `cf_audio_destroy` when done** - Clean up loaded audio resources
