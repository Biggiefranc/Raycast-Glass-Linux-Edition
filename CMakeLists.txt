cmake_minimum_required(VERSION 3.16)

project(FinDorBlur LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(Qt6 REQUIRED COMPONENTS Widgets)
find_package(KF6WindowSystem REQUIRED)

add_library(findor_blur SHARED blur_bridge.cpp)

target_link_libraries(findor_blur
    PRIVATE
    Qt6::Widgets
    KF6::WindowSystem
)

set_target_properties(findor_blur PROPERTIES
    LIBRARY_OUTPUT_DIRECTORY "${CMAKE_SOURCE_DIR}"
)