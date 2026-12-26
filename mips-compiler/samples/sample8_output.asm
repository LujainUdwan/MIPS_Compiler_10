.data
v_a: .word 0:6
v_i: .word 0
v_j: .word 0

.text
.globl main
main:
    sw $zero, v_i
    li $t0, 2
    sw $t0, v_j
    li $t0, 0
    sw $t0, v_i
L1:
    lw $t0, v_i
    li $t1, 6
    bge $t0, $t1, L2
    lw $t0, v_i
    lw $t1, v_i
    mul $t0, $t0, $t1
    lw $t1, v_i
    sll $t1, $t1, 2
    la $t2, v_a
    addu $t1, $t1, $t2
    sw $t0, 0($t1)
    lw $t0, v_i
    li $t1, 1
    addu $t0, $t0, $t1
    sw $t0, v_i
    j L1
L2:
    li $t0, 5
    sll $t0, $t0, 2
    la $t1, v_a
    addu $t0, $t0, $t1
    lw $t0, 0($t0)
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_j
    li $t1, 2
    mul $t0, $t0, $t1
    li $t1, 1
    subu $t0, $t0, $t1
    sll $t0, $t0, 2
    la $t1, v_a
    addu $t0, $t0, $t1
    lw $t0, 0($t0)
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_j
    sll $t0, $t0, 2
    la $t1, v_a
    addu $t0, $t0, $t1
    lw $t0, 0($t0)
    sll $t0, $t0, 2
    la $t1, v_a
    addu $t0, $t0, $t1
    lw $t0, 0($t0)
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    li $t0, 2
    sw $t0, v_i
    lw $t0, v_i
    sll $t0, $t0, 2
    la $t1, v_a
    addu $t0, $t0, $t1
    lw $t0, 0($t0)
    lw $t1, v_i
    sll $t1, $t1, 2
    la $t2, v_a
    addu $t1, $t1, $t2
    lw $t1, 0($t1)
    addu $t0, $t0, $t1
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    li $t0, 50
    lw $t1, v_j
    sll $t1, $t1, 2
    la $t2, v_a
    addu $t1, $t1, $t2
    sw $t0, 0($t1)
    lw $t0, v_i
    sll $t0, $t0, 2
    la $t1, v_a
    addu $t0, $t0, $t1
    lw $t0, 0($t0)
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_i
    sll $t0, $t0, 2
    la $t1, v_a
    addu $t0, $t0, $t1
    lw $t0, 0($t0)
    li $t1, 0
    sll $t1, $t1, 2
    la $t2, v_a
    addu $t1, $t1, $t2
    lw $t1, 0($t1)
    subu $t0, $t0, $t1
    lw $t1, v_i
    li $t2, 1
    addu $t1, $t1, $t2
    sll $t1, $t1, 2
    la $t2, v_a
    addu $t1, $t1, $t2
    sw $t0, 0($t1)
    li $t0, 3
    sll $t0, $t0, 2
    la $t1, v_a
    addu $t0, $t0, $t1
    lw $t0, 0($t0)
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    li $t0, 0
    sll $t0, $t0, 2
    la $t1, v_a
    addu $t0, $t0, $t1
    lw $t0, 0($t0)
    li $t1, 1
    sll $t1, $t1, 2
    la $t2, v_a
    addu $t1, $t1, $t2
    lw $t1, 0($t1)
    addu $t0, $t0, $t1
    li $t1, 2
    sll $t1, $t1, 2
    la $t2, v_a
    addu $t1, $t1, $t2
    lw $t1, 0($t1)
    addu $t0, $t0, $t1
    li $t1, 3
    sll $t1, $t1, 2
    la $t2, v_a
    addu $t1, $t1, $t2
    lw $t1, 0($t1)
    addu $t0, $t0, $t1
    li $t1, 4
    sll $t1, $t1, 2
    la $t2, v_a
    addu $t1, $t1, $t2
    lw $t1, 0($t1)
    addu $t0, $t0, $t1
    li $t1, 5
    sll $t1, $t1, 2
    la $t2, v_a
    addu $t1, $t1, $t2
    lw $t1, 0($t1)
    addu $t0, $t0, $t1
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
main_exit:
    li $v0, 10
    syscall
