.data
v_a: .word 0
v_b: .word 0
v_i: .word 0
v_j: .word 0
v_sum: .word 0
v_limit: .word 0

.text
.globl main
main:
    li $t0, 3
    sw $t0, v_a
    li $t0, 5
    sw $t0, v_b
    sw $zero, v_i
    sw $zero, v_j
    li $t0, 0
    sw $t0, v_sum
    li $t0, 4
    sw $t0, v_limit
    li $t0, 0
    sw $t0, v_i
L1:
    lw $t0, v_i
    li $t1, 3
    bge $t0, $t1, L2
    li $t0, 0
    sw $t0, v_j
L3:
    lw $t0, v_j
    li $t1, 2
    bge $t0, $t1, L4
    lw $t0, v_sum
    lw $t1, v_a
    lw $t2, v_b
    mul $t1, $t1, $t2
    addu $t0, $t0, $t1
    lw $t1, v_i
    li $t2, 4
    mul $t1, $t1, $t2
    addu $t0, $t0, $t1
    sw $t0, v_sum
    lw $t0, v_j
    li $t1, 1
    addu $t0, $t0, $t1
    sw $t0, v_j
    j L3
L4:
    lw $t0, v_i
    li $t1, 1
    addu $t0, $t0, $t1
    sw $t0, v_i
    j L1
L2:
    lw $t0, v_sum
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    li $t0, 0
    sw $t0, v_i
L5:
    lw $t0, v_i
    lw $t1, v_limit
    li $t2, 2
    mul $t1, $t1, $t2
    bge $t0, $t1, L6
    lw $t0, v_limit
    li $t1, 1
    subu $t0, $t0, $t1
    sw $t0, v_limit
    lw $t0, v_i
    li $t1, 1
    addu $t0, $t0, $t1
    sw $t0, v_i
    j L5
L6:
    lw $t0, v_i
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_limit
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
main_exit:
    li $v0, 10
    syscall
