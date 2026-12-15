# Project Setup - Creating a New Cute Framework Project

## Prerequisites

Before creating a CF project, ensure you have:

- **CMake 3.28+** - Build system generator
- **C++20 compiler** - GCC 10+, Clang 10+, MSVC 2019+, or Apple Clang 13+
- **Git** - For fetching CF as a dependency

## Project Structure

A minimal CF project has this structure:

```
my_game/
├── CMakeLists.txt      # Build configuration
└── main.cpp            # Game entry point (C++ API)
```

Or for C projects:

```
my_game/
├── CMakeLists.txt      # Build configuration
└── main.c              # Game entry point (C API)
```

## CMakeLists.txt Configuration

The CMake configuration uses `FetchContent` to automatically download CF:

```cmake
cmake_minimum_required(VERSION 3.28)
project(my_game)

# Fetch Cute Framework from GitHub
include(FetchContent)
FetchContent_Declare(
    cute
    GIT_REPOSITORY https://github.com/RandyGaul/cute_framework
)
FetchContent_MakeAvailable(cute)

# Create executable
add_executable(${PROJECT_NAME} main.cpp)

# Link against CF
target_link_libraries(${PROJECT_NAME} cute)

# Copy resources to build directory (optional)
# file(COPY ${CMAKE_SOURCE_DIR}/content DESTINATION ${CMAKE_BINARY_DIR})
```

### Key CMake Options

| Option | Purpose |
|--------|---------|
| `cute` target | Main library to link against |
| `FetchContent` | Downloads CF automatically |
| `CMAKE_BUILD_TYPE` | Debug, Release, RelWithDebInfo |

## Build Commands

### All Platforms (CMake Generate + Build)

```bash
# Create build directory and generate project
cmake -B build

# Build the project
cmake --build build
```

### Platform-Specific Generators

**Windows (Visual Studio):**
```bash
cmake -B build -G "Visual Studio 17 2022"
cmake --build build --config Release
```

**macOS (Xcode):**
```bash
cmake -B build -G Xcode
cmake --build build --config Release
```

**Linux/macOS (Unix Makefiles):**
```bash
cmake -B build -G "Unix Makefiles" -DCMAKE_BUILD_TYPE=Release
cmake --build build
```

**Ninja (All platforms, fast):**
```bash
cmake -B build -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build
```

## C vs C++ API

CF provides both C and C++ APIs. The choice is yours:

| Aspect | C API | C++ API |
|--------|-------|---------|
| File extension | `.c` | `.cpp` |
| Prefix | `cf_*` functions | Clean names via `using namespace Cute` |
| Include | `#include <cute.h>` | `#include <cute.h>` |
| Types | `CF_Result`, `CF_Sprite` | `Result`, `Sprite` |
| Functions | `cf_make_app(...)` | `make_app(...)` |

### C API Example

```c
#include <cute.h>

int main(int argc, char* argv[]) {
    int options = CF_APP_OPTIONS_WINDOW_POS_CENTERED_BIT;
    CF_Result result = cf_make_app("My Game", 0, 0, 0, 640, 480, options, argv[0]);
    if (cf_is_error(result)) return -1;

    while (cf_app_is_running()) {
        cf_app_update(NULL);
        cf_app_draw_onto_screen(true);
    }
    cf_destroy_app();
    return 0;
}
```

### C++ API Example

```cpp
#include <cute.h>
using namespace Cute;

int main(int argc, char* argv[]) {
    int options = CF_APP_OPTIONS_WINDOW_POS_CENTERED_BIT;
    Result result = make_app("My Game", 0, 0, 0, 640, 480, options, argv[0]);
    if (is_error(result)) return -1;

    while (app_is_running()) {
        app_update();
        app_draw_onto_screen(true);
    }
    destroy_app();
    return 0;
}
```

## Quick Start Commands

Create a new project from scratch:

```bash
# Create project directory
mkdir my_game && cd my_game

# Create main.cpp (see examples/project-setup/main_cpp.cpp)
# Create CMakeLists.txt (see examples/project-setup/CMakeLists.txt)

# Build and run
cmake -B build
cmake --build build
./build/my_game     # Linux/macOS
build\Debug\my_game.exe  # Windows
```

## Troubleshooting

### CMake Version Too Old

```
CMake 3.28 or higher is required. You are running version X.X.X
```

**Fix:** Update CMake from https://cmake.org/download/

### Compiler Not Found

```
No CMAKE_CXX_COMPILER could be found
```

**Fix:** Install a C++20 compiler:
- Windows: Visual Studio 2019+ with C++ workload
- macOS: `xcode-select --install`
- Linux: `sudo apt install build-essential` (Ubuntu/Debian)

### FetchContent Download Fails

```
error: RPC failed; curl 56 GnuTLS recv error
```

**Fix:** Check internet connection, or use shallow clone:
```cmake
FetchContent_Declare(
    cute
    GIT_REPOSITORY https://github.com/RandyGaul/cute_framework
    GIT_SHALLOW TRUE
)
```

### Window Doesn't Appear (macOS)

Ensure you're running from a terminal that has display access, not SSH.

### Assets Not Found

Copy your `content/` folder to the build directory:
```cmake
# Add to CMakeLists.txt
add_custom_command(TARGET ${PROJECT_NAME} POST_BUILD
    COMMAND ${CMAKE_COMMAND} -E copy_directory
    ${CMAKE_SOURCE_DIR}/content $<TARGET_FILE_DIR:${PROJECT_NAME}>/content
)
```

## Adding Resources

For games with sprites, audio, and other assets:

```
my_game/
├── CMakeLists.txt
├── main.cpp
└── content/
    ├── sprites/
    │   └── player.ase
    └── sounds/
        └── jump.ogg
```

Load resources relative to the executable:
```cpp
CF_Sprite player = cf_make_sprite("content/sprites/player.ase");
cf_audio_load_ogg("content/sounds/jump.ogg", "jump");
```
