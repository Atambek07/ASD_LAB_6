cmake_minimum_required(VERSION 3.20)
project(LAB_6)

set(CMAKE_CXX_STANDARD 14)

# В каждом .cpp своя main(), поэтому одна цель на файл
foreach(t Lab6_DoublyList SR1_SwapNeighbours SR2_SortList SR3_CircularList SR4_MergeLists)
    add_executable(${t} ${t}.cpp)
endforeach()
