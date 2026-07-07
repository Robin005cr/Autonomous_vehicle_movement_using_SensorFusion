# CMakeList.txt : CMake project for State_Estimation, include source and define
# project specific logic here.
#
cmake_minimum_required(VERSION 3.10)
# Enable Hot Reload for MSVC compilers if supported.

if (POLICY CMP0141)
  cmake_policy(SET CMP0141 NEW)
  set(CMAKE_MSVC_DEBUG_INFORMATION_FORMAT "$<IF:$<AND:$<C_COMPILER_ID:MSVC>,$<CXX_COMPILER_ID:MSVC>>,$<$<CONFIG:Debug,RelWithDebInfo>:EditAndContinue>,$<$<CONFIG:Debug,RelWithDebInfo>:ProgramDatabase>>")
endif()

project(State_Estimation)

set(CMAKE_CXX_STANDARD 17)

# Include directories
include_directories(${PROJECT_SOURCE_DIR}/header)

# Source files
file(GLOB_RECURSE SOURCES ${PROJECT_SOURCE_DIR}/src/*.cpp)
file(GLOB_RECURSE HEADERS ${PROJECT_SOURCE_DIR}/header/*.hpp)

# Add executable
add_executable(State_Estimation ${SOURCES} ${HEADERS})

if (CMAKE_VERSION VERSION_GREATER 3.12)
  set_property(TARGET State_Estimation PROPERTY CXX_STANDARD 20)
endif()

# Enable testing
enable_testing()

# Download and add GoogleTest
include(FetchContent)
FetchContent_Declare(
  googletest
  URL https://github.com/google/googletest/archive/refs/heads/main.zip
)
FetchContent_MakeAvailable(googletest)

# Add your test executable
add_executable(test_digital_clock test/test_digital_clock.cpp src/digital_clock.cpp)
target_link_libraries(test_digital_clock gtest_main)
target_include_directories(test_digital_clock PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/header)

# Register the test with CTest
add_test(NAME DigitalClockTest COMMAND test_digital_clock)