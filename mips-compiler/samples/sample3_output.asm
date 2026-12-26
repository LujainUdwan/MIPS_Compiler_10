.data
v_x: .word 0
v_y: .word 0
v_k: .word 0
v_i: .word 0

.text
.globl main
main:
    li $t0, 5
    sw $t0, v_x
    li $t0, 10
    sw $t0, v_y
    li $t0, 2
    sw $t0, v_k
    li $t0, 0
    sw $t0, v_i
    lw $t0, v_y
    li $t1, 8
    ble $t0, $t1, L1
    lw $t0, v_y
    li $t1, 1
    addu $t0, $t0, $t1
    sw $t0, v_x
L1:
    lw $t0, v_x
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
L2:
    lw $t0, v_i
    li $t1, 3
    bge $t0, $t1, L3
    lw $t0, v_k
    li $t1, 2
    mul $t0, $t0, $t1
    sw $t0, v_k
    lw $t0, v_i
    li $t1, 1
    addu $t0, $t0, $t1
    sw $t0, v_i
    j L2
L3:
    lw $t0, v_k
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_k
    li $t1, 0
    bge $t0, $t1, L4
    li $t0, 99
    sw $t0, v_y
    j L5
L4:
    lw $t0, v_y
    li $t1, 1
    subu $t0, $t0, $t1
    sw $t0, v_y
L5:
    lw $t0, v_y
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
main_exit:
    li $v0, 10
    syscall
