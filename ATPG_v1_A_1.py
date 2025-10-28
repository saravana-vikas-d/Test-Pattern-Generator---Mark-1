#Importing necessary modules
import os
import re
import json

def func_correct(func):
    try:
        #expr = func.replace(' ', ' and ').replace('!', 'not ').replace('+', ' or ').replace('^', ' xor ').replace(' and  or  and ', ' or ')
        expr = func.replace(' ', ' and ').replace('!', 'not ').replace('+', ' or ').replace(' and  or  and ', ' or ')
        return expr

    except Exception as e:
        return "Error in func_read"
    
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


#Step A: Extraction and Processing of Cell Information

#************************************************************************************
#Step A.1: Extracting Cell Information from Library Files
#********************************************************************************

try:
    #Storing the current working directory
    cwd = os.getcwd()
    print("Current working directory:", cwd)
    print()

    #Creating a directory for extracted cell info if it doesn't exist
    if not os.path.exists("extracted_cell_info"):
        os.makedirs("extracted_cell_info")

    #Changing the current working directory to the library path
    lib_path = r"E:\VIT\Projects\ATPG\lib"
    os.chdir(lib_path)

    #Listing all files in the library directory
    lib_file_list = os.listdir()
    print("Step A.1: Extracting cell info from libraries.")
    print("Current working directory:", os.getcwd())
    print("Extracting cell information - cell name, input pins, output pins, output functions and type of cell")

    comb_func_list = ["N30", "N35", "QBINT", "NET536", "N5", "N0", "IQ"]  #list of sequential cell functions

    #Creating a "extracted_cell_info" file for each lib file and writing cell properties to it
    for file in lib_file_list:
        print("Extracting cell information from",file)

        #Opening and reading the library file
        with open(file, "r") as libfh:
            lib_file_txt = libfh.read()

            #Extracting cell info from the library file
            cell_info_list = re.split(r'[^_]cell\s\(', lib_file_txt)

            #Removing the first element which is not a cell info (contains general library info)
            cell_info_list.pop(0)

            #Forming the extracted_cell_info file name
            ex_cell_info_file_name = cwd + "\\extracted_cell_info\\" + file[0:-4] + "_extracted_cell_info.txt"    #file[0:-4] - removing .lib extension

            #Opening the extracted_cell_info file in write mode
            with open(ex_cell_info_file_name, "w", newline="") as cellfh:

                #Writing cell info to the cell info file in json format
                for cell in cell_info_list:
                    cell_info_dict = {}

                    #Extracting cell name
                    cell_name = re.search(r"(\w+)\)", cell)
                    cell_info_dict["Cellname"] = cell_name.group(1)
                    
                    #Extracting output pins and their functions
                    o_pins = re.findall(r" pin \((\w+)\) \{\s*direction : \"?output\"?;\s*function : \"?(.*)\"", cell)
                    o_dict = dict(o_pins)

                    #Extracting type of cell - combinational or sequential or unknown(no output function)
                    if not o_dict:          #empty output pins dictionary - no output function defined for the cell
                        cell_info_dict["type"] = "unknown"
                    else:
                        for value in o_dict.values():       #segregating combinational and sequential cells based on output functions
                            if value in comb_func_list:
                                cell_info_dict["type"] = "sequential"
                                break
                        else:
                            cell_info_dict["type"] = "combinational"

                    #Writing Output pins along with their functions to the dictionary
                    cell_info_dict["Output"] = o_dict

                    #Extracting input pins
                    i_pins = re.findall(r" pin \((\w+)\) \{\s*direction : \"?input\"?;", cell)
                    cell_info_dict["Input"] = i_pins

                    #Writing the cell info dictionary to the cell info file in json format
                    json.dump(cell_info_dict, cellfh)

                    #****************Remove this line if it makes an issue while reading the file using json.load()****************
                    cellfh.write("\n")   #newline for better readability

except (FileNotFoundError) as e1:
    print("Error in Step A.1: Extracting cell info from libraries.")
    print("File not found:", e1)

except (NotADirectoryError) as e2:
    print("Error in Step A.1: Extracting cell info from libraries.")
    print("Not a directory: Unexpected directories in lib folder", e2)

except (PermissionError) as e3:
    print("Error in Step A.1: Extracting cell info from libraries.")
    print("Cannot change directory:", e3)

print()
#************************************************************************************


#************************************************************************************
#Step A.2: Extracting Cell Information from Library Files
#************************************************************************************

try:
    #Changing the current working directory to the library path
    os.chdir(cwd)

    #Creating a directory for extracted cell info if it doesn't exist
    if not os.path.exists("cell_info"):
        os.makedirs("cell_info")

    #Changing the current working directory to the extracted_cell_info directory
    ex_path = cwd + "\\extracted_cell_info"
    os.chdir(ex_path)

    #Listing all files in the library directory
    ex_cell_info_file_list = os.listdir()
    print("Step A.2: Extracting fault collapse information (fault equivalence and fault dominance) from extracted_cell_info files.")

    #Creating a "cell_info" file for each extracted_cell_info and writing processed info into it
    for ex_cell_info_file in ex_cell_info_file_list:
        print("Extracting fault collapse information from", ex_cell_info_file)

        #Creating and writing to the cell_info file
        cell_info_file_name = cwd + "\\cell_info\\" + ex_cell_info_file[0:-24] + ".txt"   #removing _extracted_cell_info.txt
        
        #Opening and reading the extracted_cell_info file
        with open(ex_cell_info_file, "r") as ex_fh:
            #Opening the cell_info file in write mode
            with open(cell_info_file_name, "w", newline="") as fh:
                for line in ex_fh:
                    data = json.loads(line)

                    expr_dict = {}           #making an expression dictionary with processed expressions
                    for output in data["Output"]:
                        if output:
                            expr = func_correct(data["Output"][output])     #built-in function to process the expression
                            expr_dict[output] = expr
                        else:
                            expr_dict[output] = "unknown"

                    #Writing the processed expressions back to the data dictionary
                    data["Output"] = expr_dict
                    
                    equi_dict = {}
                    #Extracting equivalence for outputs
                    for output in data["Output"]:
                        if data["type"] == "combinational":
                            equi_dict[output] = find_equivalence(output, data["Output"][output], data["Input"])
                        else:
                            equi_dict[output] = "unknown"
                    data["Equivalence"] = equi_dict

                    #Writing the cell info dictionary to the cell info file in json format
                    json.dump(data, fh)

                    #****************Remove this line if it makes an issue while reading the file using json.load()****************
                    fh.write("\n")   #newline for better readability

except (FileNotFoundError, NotADirectoryError, PermissionError) as e:
    print("Error in Step 2: Extracting equivalence and dominance from cell info.")
    print("Cannot change directory:", e)
