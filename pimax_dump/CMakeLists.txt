cmake_minimum_required(VERSION 3.10)

project(pimax_dump)

add_executable(pimax_dump)

target_sources(pimax_dump PRIVATE main.cpp)

target_include_directories(pimax_dump PRIVATE "C:/Program Files/Pimax/Sdk/Include/")

find_package(jsoncpp REQUIRED)
target_link_libraries(pimax_dump jsoncpp)