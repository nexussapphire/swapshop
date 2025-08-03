#!/usr/bin/python
from os.path import basename, join
from tempfile import TemporaryDirectory
from os import chdir, listdir, remove
from swapshop import main as app

FILE_COUNT = 10


def main():
    tmp = TemporaryDirectory()
    chdir(tmp.name)
    while True:
        writeFiles(tmp.name)
        app()
        for pair in readFiles(tmp.name):
            print(f'file:{pair[0]} content:{pair[1]}')
        if input("q to quit") == 'q':
            break
        for file in listdir(tmp.name):
            remove(file)


def writeFiles(temp:str):
    result = []
    for i in range(1,1 + FILE_COUNT):
        file_path = join(temp, str(i))
        result.append([i,file_path])
        with open(file_path,'w') as f:
            f.write(str(i))

    return result


def readFiles(temp:str):
    result = []
    for file in listdir(temp):
        with open(join(temp, file),'r') as f:
            content = f.read()

        result.append([])
        result[-1].extend([file, content])

    result.sort()

    return result


main()
