.data
v_a: .word 0
v_b: .word 0
v_old: .word 0
v_max: .word 0
v_min: .word 0

.text
.globl main
main:
    li $t0, 8
    sw $t0, v_a
    li $t0, 3
    sw $t0, v_b
    lw $t0, v_a
    sw $t0, v_old
    sw $zero, v_max
    sw $zero, v_min
    lw $t1, v_a
    lw $t2, v_b
    ble $t1, $t2, L1
    lw $t3, v_a
    move $t0, $t3
    j L2
L1:
    lw $t4, v_b
    move $t0, $t4
L2:
    sw $t0, v_max
    lw $t1, v_a
    lw $t2, v_b
    bge $t1, $t2, L3
    lw $t3, v_a
    move $t0, $t3
    j L4
L3:
    lw $t4, v_b
    move $t0, $t4
L4:
    sw $t0, v_min
    lw $t0, v_max
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_min
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    li $t0, 0
    sw $t0, v_a
    lw $t0, v_old
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_a
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    li $t0, 100
    lw $t2, v_a
    li $t3, 0
    bne $t2, $t3, L5
    li $t4, 1
    move $t1, $t4
    j L6
L5:
    li $t5, 2
    move $t1, $t5
L6:
    li $t2, 10
    mul $t1, $t1, $t2
    addu $t0, $t0, $t1
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t1, v_b
    li $t2, 5
    ble $t1, $t2, L7
    li $t3, 1
    move $t0, $t3
    j L8
L7:
    lw $t5, v_b
    li $t6, 2
    ble $t5, $t6, L9
    li $t7, 2
    move $t4, $t7
    j L10
L9:
    li $t8, 3
    move $t4, $t8
L10:
    move $t0, $t4
L8:
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
main_exit:
    li $v0, 10
    syscall
