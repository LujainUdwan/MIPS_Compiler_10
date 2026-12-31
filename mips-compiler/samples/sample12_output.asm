.data
v_i: .word 0
v_x: .word 0
v_total: .word 0

.text
.globl main
main:
    sw $zero, v_i
    li $t0, 7
    sw $t0, v_x
    li $t0, 0
    sw $t0, v_total
    li $t0, 0
    sw $t0, v_i
L1:
    lw $t0, v_i
    li $t1, 2
    li $t2, 5
    mul $t1, $t1, $t2
    bge $t0, $t1, L2
    lw $t0, v_total
    li $t1, 60
    li $t2, 60
    mul $t1, $t1, $t2
    addu $t0, $t0, $t1
    li $t1, 4
    li $t2, 25
    mul $t1, $t1, $t2
    addu $t0, $t0, $t1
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
    lw $t0, v_x
    li $t1, 2
    li $t2, 3
    mul $t1, $t1, $t2
    addu $t0, $t0, $t1
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_x
    li $t1, 2
    addu $t0, $t0, $t1
    li $t1, 3
    addu $t0, $t0, $t1
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t1, v_x
    li $t2, 2
    li $t3, 2
    addu $t2, $t2, $t3
    ble $t1, $t2, L3
    li $t3, 10
    li $t4, 10
    mul $t3, $t3, $t4
    move $t0, $t3
    j L4
L3:
    li $t4, 5
    li $t5, 6
    subu $t4, $t4, $t5
    move $t0, $t4
L4:
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
L5:
    lw $t0, v_x
    li $t1, 10
    li $t2, 8
    subu $t1, $t1, $t2
    ble $t0, $t1, L6
    lw $t0, v_x
    li $t1, 1
    li $t2, 1
    addu $t1, $t1, $t2
    subu $t0, $t0, $t1
    sw $t0, v_x
    j L5
L6:
    lw $t0, v_x
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
main_exit:
    li $v0, 10
    syscall
