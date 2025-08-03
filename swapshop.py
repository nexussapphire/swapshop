#!/usr/bin/python
from sys import argv, exit
from os.path import isdir, abspath, join
from os import get_terminal_size, getcwd, listdir, system
from math import ceil
from shutil import move


def main():
    options = parseArgs()
    if options['dir'] == None:
        directory = getcwd()
    else:
        directory = options['dir']

    suffix = options['suffix']
    del options
    dir_files = getFiles(directory, suffix)
    swap = []
    # -1 = end of last list -2 = broken list
    origin = [-1]
    orig_count = 0
    page = 0
    flags = {"break":False, "reset":False, "finalize":False}

    while True:
        if orig_count > 0:
            flags["reset"] = True
            if origin[-1] == -1:
                flags["finalize"] = True
                flags["break"] = False
            else:
                flags["break"] = True
                flags["finalize"] = False

        else:
            for flag in flags:
                flags[flag] = False

        option = ""
        for flag in flags:
            if flags[flag]:
                option += flag[0].upper() + ')' + flag[1:] + ' '

        page, user = selectFiles(dir_files, option, swap, origin, orig_count, page)
        match user:
            case 'b':
                if flags['break']:
                    if 'y' in input("If you break the chain, the last file will appended with .untitled y/n: ").lower():
                        origin.extend([-2,-1])

            case 'r':
                if flags['reset']:
                    if 'y' in input("Are you sure you want to reset the last chain y/n?: ").lower():
                        if origin[-1] == -1:
                            origin.pop()
                            if origin[-1] == -2:
                                origin.pop()

                        while origin[-1] != swap[-1]:
                            swap.pop()

                        origin.pop()
                        origin.append(-1)
                        swap.pop()
                        orig_count -= 1

            case 'f':
                if flags['finalize']:
                    if showChang(directory, dir_files, swap, origin, orig_count):
                        system('clear')
                        return

            case _:
                if user.isdigit():
                    i_user = int(user) - 1
                    if i_user >= 0 and i_user < len(dir_files):
                        if origin[-1] == -1 and i_user not in swap:
                            origin.pop()
                            origin.append(i_user)
                            swap.append(i_user)
                            orig_count += 1
                        elif i_user == origin[-1] and i_user != swap[-1]:
                            origin.append(-1)
                        elif i_user not in swap:
                            swap.append(i_user)
                        else:
                            input("Invalid selection - press enter to continue: ")


def showChang(directory:str, dir_files:list[str], swap:list[int], origin:list[int], orig_count:int):
    swap_order = genSwapOrder(swap, origin)
    title = ["Pending changes - {} origins".format(orig_count)]
    lines = []
    orig_indx = 0
    tmp = 0
    for pair in swap_order:
        if pair[1] < 0:
            lines.append('--- origin{} ---'.format(dir_files[origin[orig_indx]]))
            orig_indx += 1
            if pair[1] == -1:
                lines.append('{} --> {}'.format(dir_files[pair[0]],dir_files[pair[0]] + '.tmp'))
                tmp = pair[0]
            else:
                lines.append('{} --> {}'.format(dir_files[pair[0]],dir_files[pair[0]] + '.untitled'))

        elif pair[0] == -1:
            lines.append('{} --> {}'.format(dir_files[tmp] + '.tmp', dir_files[pair[1]]))

        else:
            lines.append('{} --> {}'.format(dir_files[pair[0]], dir_files[pair[1]])) 

    footer = ["Apply pending changes? y/c: "]
    _, response = renderList(lines, 0, title, footer)
    if 'y' in response:
        moveFiles(directory, dir_files, swap_order)
        return True
    else:
        return False


def moveFiles(directory:str, dir_files:list[str], swap_order:list[list[int]]):
    tmp = -1
    system('clear')
    for i,pair in enumerate(swap_order, 1):
        src = ""
        dest = ""
        if pair[0] > -1:
            src = join(directory, dir_files[pair[0]])

        if pair[1] > -1:
            dest = join(directory, dir_files[pair[1]])

        if pair[1] < 0:
            if pair[1] == -1:
                dest = src + '.tmp'
                tmp = pair[0]
            else:
                dest = src + '.untitled'

        elif pair[0] == -1:
            src = join(directory,dir_files[tmp]) + '.tmp'
            tmp = -1

        print(move(src, dest), '{}%'.format(round(100 * (i / len(swap_order)))))

    input("Press enter to exit: ")


def genSwapOrder(swap:list[int], origin:list[int])->list[list[int]]:
    #-1 = tmp -2 = orphaned [src, dest]
    swap_order = []
    for i, orig in enumerate(origin):
        loop = True
        if orig < 0:
            continue

        end = len(swap)
        if origin[i+1] == -2:
            if origin[i+2] >= 0:
                end = swap.index(origin[i+2])
            loop = False

        else:
            if origin[i+1] >= 0:
                end = swap.index(origin[i+1])

        swp = swap[swap.index(orig):end]
        len_swp = len(swp) - 1

        if loop:
            swap_order.append([])
            swap_order[-1].extend([swp[-1], -1])
        else:
            swap_order.append([])
            swap_order[-1].extend([swp[-1],-2])

        for i,_ in enumerate(swp):
            rev = len_swp - i
            print(rev)
            if rev < 1:
                if loop:
                    swap_order.append([])
                    swap_order[-1].extend([-1 , swp[0]])

                break

            swap_order.append([])
            swap_order[-1].extend([swp[rev-1], swp[rev]])

    return swap_order


def selectFiles(dir_files:list[str], options:str, swap:list[int], origin:list[int], orig_count:int , page:int):
    title = ["Swapshop - file selection"]
    lines = []
    footer = []
    if origin[-1] == -1:
        footer.append("{} origins - Select file to start swap chain".format(orig_count))
    else:
        footer.append("{} origins - Start: {} - last: {}".format(orig_count, origin[-1] + 1, swap[-1] + 1))

    footer.append("{}Q)uit - selection: ".format(options))
    for i,file in enumerate(dir_files):
        check = ' '
        if i in swap:
            check = '✔'

        lines.append("{}{}){}".format(check, i + 1, file))

    return renderList(lines, page, title, footer)


def renderList(lines:list[str], page:int, header:list[str], footer:list[str]):
    buffer = len(header) + len(footer)
    size = get_terminal_size()
    t_len = len(header[0])
    l_len = len(lines)
    length = size[1] - buffer
    pages = [page, ceil(l_len / length) - 1]
    while True:
        system('clear')
        size = get_terminal_size()
        length = size[1] - buffer
        pages[1] = ceil(l_len / length) - 1
        if pages[0] > pages[1]:
            pages[0] = pages[1]

        if pages[1] > 0:
            page_s = "N)ext P)revious I)ndex page {} of {}".format(pages[0] + 1, pages[1] + 1)
        else:
            page_s = ""

        print(header[0] + (' ' * (size[0] - (t_len + len(page_s)))) + page_s)
        for head in header[1:]:
            print(head)

        start = pages[0] * length
        end = start + length
        if end > l_len:
            end = l_len

        for line in lines[start:end]:
            print(line)

        for foot in footer[:-1]:
            print(foot)

        user = input(footer[-1])
        if pages[1] > 0:
            match user.lower():
                case 'n':
                    if pages[0] < pages[1]:
                        pages[0] += 1
                    else:
                        pages[0] = 0

                    continue

                case 'p':
                    if pages[0] > 0:
                        pages[0] -= 1
                    else:
                        pages[0] = pages[1]

                    continue

                case 'i':
                    user = input(f"What page do you wan't to jump to?: ")
                    if user.isdigit():
                        user_i = int(user)
                        if user_i > 0 and user_i <= pages[1] + 1:
                            pages[0] = user_i - 1

                    continue

        match user.lower():
            case "":
                continue

            case 'q':
                system('clear')
                quit()

            case _:
                return pages[0], user.lower()

    
def getFiles(directory:str, suffix:str):
    dir_files = listdir(directory)
    tmp = []
    if suffix is not None:
        suf_len = len(suffix)
        for file in dir_files:
            if file[-suf_len:] == suffix:
                tmp.append(file)

        if len(tmp) > 0:
            dir_files = tmp.copy()
            tmp.clear()
    
    for file in dir_files:
        tmp.append([])
        num_s = ""
        for char in file:
            if char.isdigit():
                num_s += char
            elif num_s != "":
                tmp[-1].append(int(num_s))
                num_s = ""

        if num_s != "":
            tmp[-1].append(int(num_s))

        tmp[-1].append(file)

    dir_files = tmp.copy()
    tmp.clear()
    for i in range(len(dir_files)):
        if i >= len(dir_files) - 1:
            break
        while i < len(dir_files) and len(dir_files[i]) < 2 :
            tmp.append(dir_files.pop(i)[0])
    try:
        dir_files.sort()
    except:
        print("No files have been sorted.")
        
    for i in range(len(dir_files)):
        dir_files[i] = dir_files[i][-1]

    dir_files.extend(tmp)

    return dir_files


def parseArgs()->dict[str,str]:
    arg_len = len(argv)
    options = {"dir":None, "suffix":".mkv"}
    if arg_len > 1:
        for i, arg in enumerate(argv):
            if arg == '-n':
                options['suffix'] = None
                continue

            if i < arg_len - 1:
                match arg.lower():
                    case '-d':
                            directory = abspath(argv[i + 1])
                            if isdir(directory):
                                if len(listdir(directory)) > 0:
                                    options['dir'] = directory

                    case '-f':
                        if options['suffix'] != None:
                            options['suffix'] = argv[i + 1]

    return options


if __name__ == '__main__':
    main()
