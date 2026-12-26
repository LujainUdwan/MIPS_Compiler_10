.data
v_i: .word 0
v_n: .word 0
v_total: .word 0

.text
.globl main
main:
    sw $zero, v_i
    li $t0, 0
    sw $t0, v_n
    li $t0, 7
    sw $t0, v_total
    li $t0, 0
    sw $t0, v_i
L1:
    lw $t0, v_i
    lw $t1, v_n
    bge $t0, $t1, L2
    li $t0, 0
    sw $t0, v_total
    lw $t0, v_i
    li $t1, 1
    addu $t0, $t0, $t1
    sw $t0, v_i
    j L1
L2:
    lw $t0, v_total
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_i
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
L3:
    lw $t0, v_n
    li $t1, 0
    ble $t0, $t1, L4
    li $t0, 999
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_n
    li $t1, 1
    subu $t0, $t0, $t1
    sw $t0, v_n
    j L3
L4:
    li $t0, 1
    li $t1, 2
    ble $t0, $t1, L5
    li $t0, 999
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
L5:
    li $t0, 3
    sw $t0, v_n
    li $t0, 0
    sw $t0, v_i
L6:
    lw $t0, v_i
    lw $t1, v_n
    bge $t0, $t1, L7
    lw $t0, v_total
    lw $t1, v_i
    addu $t0, $t0, $t1
    sw $t0, v_total
    lw $t0, v_i
    li $t1, 1
    addu $t0, $t0, $t1
    sw $t0, v_i
    j L6
L7:
    lw $t0, v_total
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_i
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
main_exit:
    li $v0, 10
    syscall
