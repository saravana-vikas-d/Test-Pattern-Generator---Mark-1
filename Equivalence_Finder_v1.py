def generate_combinations(num_in):
    combinations = []
    # For n inputs, there are 2^n combinations
    for i in range(2 ** num_in):
        combination = []
        #shifting binary representation to get each input's value
        for j in range((num_in - 1), -1, -1):
            combination.append((i >> j) & 1)
        combinations.append(combination)
    return combinations

def truthtable_generator(output, expr, inputs):
    #output - string
    #expr - string
    #inputs - list of input pin names

    # Create a list to hold the truth table columns
    truth_table_t = []

    # Generate all combinations of input values in a nested list
    num_in = len(inputs)
    combinations = generate_combinations(num_in)

    header = ["ff"] # First column header for fault-free
    column = []

    for combination in combinations:
        values_dict = dict(zip(inputs, combination))
        result = eval(expr, {}, values_dict)

        if result:
            result = 1
        else:
            result = 0

        column.append(result)

    truth_table_t.append(column)

    # Input Stuck at 0 and 1 columns
    for i in range(len(inputs)):
        for value in [0, 1]:
            column = []
            header.append(inputs[i] + "_SA" + str(value))
            for combination in combinations:
                temp_combination  = list(combination)
                temp_combination[i] = value
                values_dict = dict(zip(inputs, temp_combination))
                result = eval(expr, {}, values_dict)

                if result:
                    result = 1
                else:
                    result = 0

                column.append(result)
            truth_table_t.append(column)

    # Output Stuck at 0 and 1 columns
    header = header + [output + "_SA0", output + "_SA1"]
    truth_table_t.append([0] * len(combinations))
    truth_table_t.append([1] * len(combinations))

    #transpose the truth table to get rows
    truth_table = list(map(list, zip(*truth_table_t)))
    
    return [header, truth_table]

def truthtable_correct(truth_table):
    for i in range(len(truth_table)):
        for j in range(1, len(truth_table[i])):
            if truth_table[i][j] == truth_table[i][0]:
                truth_table[i][j] = None
            
    return truth_table

def find_equivalence(output, expr, inputs, print_en = 0):
    num_in = len(inputs)

    list = truthtable_generator(output, expr, inputs)
    header = list[0]
    truthtable = list[1]

    truthtable_c = truthtable_correct(truthtable)

    #Printing the truth table
    if (print_en):
        for val in header:
            print(val, end="\t")
        print()
        for row in truthtable_c:
            for val in row:
                print(val, end="\t")
            print()

    equivalence_list = []
    for i in range(1, len(header)):   #2 for each input, 2 for output and 1 for fault_free
        for j in range((i+1), (len(header))):
            equivalence_list.append([i, j])
    
    for i in range(1, len(header)):
        for j in range((i+1), (len(header))):
            for k in range(2 ** num_in):        #Traversing through rows
                if (truthtable_c[k][i] != truthtable_c[k][j]):
                    equivalence_list.remove([i, j])
                    break
    
    #*********************************************************
    equivalence_list_c = []
    for i in range(1, len(header)):
        c_list = [i]
        ind = 0
        while (ind < len(equivalence_list)):
            if (i in equivalence_list[ind]):
                temp = equivalence_list[ind].copy()
                temp.remove(i)
                c_list.append(temp[0])
                equivalence_list.remove(equivalence_list[ind])
                
            else:
                for val in c_list:
                    if (val in equivalence_list[ind]):
                        equivalence_list.remove(equivalence_list[ind])
                        break
                else:
                    ind = ind + 1

        if len(c_list) > 1:
            equivalence_list_c.append(c_list)

    equivalence_list_sa = []
    for i in range(len(equivalence_list_c)):
        temp = []
        for j in range(len(equivalence_list_c[i])):
            temp.append(header[equivalence_list_c[i][j]])
        equivalence_list_sa.append(temp)

    return equivalence_list_sa

#Example usage
res = find_equivalence("Z", "(not (((A0 and A1) or B0) or C0))", ["A0", "A1", "B0", "C0"], 1)
print(res)
