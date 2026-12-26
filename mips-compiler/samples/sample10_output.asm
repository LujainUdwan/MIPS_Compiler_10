.data
v_values: .word 0:5
v_n: .word 0
v_i: .word 0
f6_square_n: .word 0
f7_combine_a: .word 0
f7_combine_b: .word 0
f7_combine_c: .word 0
f7_combine_d: .word 0
f7_combine_result: .word 0
f6_sum_to_n: .word 0
f6_sum_to_i: .word 0
f6_sum_to_total: .word 0

.text
.globl main
main:
    li $t0, 3
    sw $t0, v_n
    sw $zero, v_i
    li $t0, 1
    li $t1, 2
    li $t2, 3
    li $t3, 4
    move $a0, $t0
    move $a1, $t1
    move $a2, $t2
    move $a3, $t3
    jal fn_combine
    move $t0, $v0
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    li $t0, 1
    move $a0, $t0
    jal fn_square
    move $t0, $v0
    li $t1, 2
    addi $sp, $sp, -4
    sw $t0, 0($sp)
    move $a0, $t1
    jal fn_square
    lw $t0, 0($sp)
    addi $sp, $sp, 4
    move $t1, $v0
    lw $t2, v_n
    lw $t3, v_n
    addi $sp, $sp, -4
    sw $t0, 0($sp)
    addi $sp, $sp, -4
    sw $t1, 0($sp)
    addi $sp, $sp, -4
    sw $t2, 0($sp)
    move $a0, $t3
    jal fn_square
    lw $t2, 0($sp)
    addi $sp, $sp, 4
    lw $t1, 0($sp)
    addi $sp, $sp, 4
    lw $t0, 0($sp)
    addi $sp, $sp, 4
    move $t3, $v0
    move $a0, $t0
    move $a1, $t1
    move $a2, $t2
    move $a3, $t3
    jal fn_combine
    move $t0, $v0
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_n
    li $t1, 2
    mul $t0, $t0, $t1
    lw $t1, v_n
    li $t2, 1
    addu $t1, $t1, $t2
    addi $sp, $sp, -4
    sw $t0, 0($sp)
    move $a0, $t1
    jal fn_square
    lw $t0, 0($sp)
    addi $sp, $sp, 4
    move $t1, $v0
    addu $t0, $t0, $t1
    lw $t1, v_n
    subu $t0, $t0, $t1
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_n
    move $a0, $t0
    jal fn_square
    move $t0, $v0
    li $t1, 9
    blt $t0, $t1, L1
    li $t0, 10
    move $a0, $t0
    jal fn_sum_to
    move $t0, $v0
    li $t1, 2
    addi $sp, $sp, -4
    sw $t0, 0($sp)
    move $a0, $t1
    jal fn_square
    lw $t0, 0($sp)
    addi $sp, $sp, 4
    move $t1, $v0
    sll $t1, $t1, 2
    la $t2, v_values
    addu $t1, $t1, $t2
    sw $t0, 0($t1)
L1:
    li $t0, 4
    sll $t0, $t0, 2
    la $t1, v_values
    addu $t0, $t0, $t1
    lw $t0, 0($t0)
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    li $t0, 0
    sw $t0, v_i
L2:
    lw $t0, v_i
    li $t1, 2
    bgt $t0, $t1, L3
    lw $t0, v_i
    move $a0, $t0
    jal fn_sum_to
    move $t0, $v0
    lw $t1, v_i
    addi $sp, $sp, -4
    sw $t0, 0($sp)
    move $a0, $t1
    jal fn_square
    lw $t0, 0($sp)
    addi $sp, $sp, 4
    move $t1, $v0
    mul $t0, $t0, $t1
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_i
    li $t1, 1
    addu $t0, $t0, $t1
    sw $t0, v_i
    j L2
L3:
main_exit:
    li $v0, 10
    syscall
fn_square:
    addi $sp, $sp, -4
    sw $ra, 0($sp)
    sw $a0, f6_square_n
    lw $t0, f6_square_n
    lw $t1, f6_square_n
    mul $t0, $t0, $t1
    move $v0, $t0
    j fn_square_end
    li $v0, 0
fn_square_end:
    lw $ra, 0($sp)
    addi $sp, $sp, 4
    jr $ra
fn_combine:
    addi $sp, $sp, -4
    sw $ra, 0($sp)
    sw $a0, f7_combine_a
    sw $a1, f7_combine_b
    sw $a2, f7_combine_c
    sw $a3, f7_combine_d
    lw $t0, f7_combine_a
    li $t1, 1000
    mul $t0, $t0, $t1
    lw $t1, f7_combine_b
    li $t2, 100
    mul $t1, $t1, $t2
    addu $t0, $t0, $t1
    sw $t0, f7_combine_result
    lw $t0, f7_combine_result
    lw $t1, f7_combine_c
    li $t2, 10
    mul $t1, $t1, $t2
    addu $t0, $t0, $t1
    lw $t1, f7_combine_d
    addu $t0, $t0, $t1
    sw $t0, f7_combine_result
    lw $t0, f7_combine_result
    move $v0, $t0
    j fn_combine_end
    li $v0, 0
fn_combine_end:
    lw $ra, 0($sp)
    addi $sp, $sp, 4
    jr $ra
fn_sum_to:
    addi $sp, $sp, -4
    sw $ra, 0($sp)
    sw $a0, f6_sum_to_n
    sw $zero, f6_sum_to_i
    li $t0, 0
    sw $t0, f6_sum_to_total
    li $t0, 1
    sw $t0, f6_sum_to_i
L4:
    lw $t0, f6_sum_to_i
    lw $t1, f6_sum_to_n
    bgt $t0, $t1, L5
    lw $t0, f6_sum_to_total
    lw $t1, f6_sum_to_i
    addu $t0, $t0, $t1
    sw $t0, f6_sum_to_total
    lw $t0, f6_sum_to_i
    li $t1, 1
    addu $t0, $t0, $t1
    sw $t0, f6_sum_to_i
    j L4
L5:
    lw $t0, f6_sum_to_total
    move $v0, $t0
    j fn_sum_to_end
    li $v0, 0
fn_sum_to_end:
    lw $ra, 0($sp)
    addi $sp, $sp, 4
    jr $ra
