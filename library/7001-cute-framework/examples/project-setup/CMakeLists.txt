cmake_minimum_required(VERSION 3.28)
project(my_game)

# Fetch Cute Framework from GitHub
include(FetchContent)
FetchContent_Declare(
    cute
    GIT_REPOSITORY https://github.com/RandyGaul/cute_framework
)
FetchContent_MakeAvailable(cute)

# Create executable (change main.cpp to main.c for C projects)
add_executable(${PROJECT_NAME} main.cpp)

# Link against Cute Framework
target_link_libraries(${PROJECT_NAME} cute)

# Optional: Copy content folder to build directory
# Uncomment if you have a content/ folder with assets
# add_custom_command(TARGET ${PROJECT_NAME} POST_BUILD
#     COMMAND ${CMAKE_COMMAND} -E copy_directory
#     ${CMAKE_SOURCE_DIR}/content $<TARGET_FILE_DIR:${PROJECT_NAME}>/content
# )
