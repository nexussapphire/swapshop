# Swapshop

Swapshop is a basic python script that helps you swap files in a circular fashion. I threw it together to help me fix the mess I made ripping my shows from DVDs for my movie server.

> [!WARNING]
> This is a small script and might only be updated when I use it. Please feel free to fork it if you find the code as a useful base for your own projects.(Not that it's all that complicated.)

## Using the program

### Launching the program

In terminal you can launch the program like any other script or executable in the terminal. By default the application will point to the current working directory and filter out anything that isn't `.mkv`. 

### Typical command

```sh
$ ./swapshop.py -d ~/Remote/Shows/Supernatural/Season\ 10

# If running via python command is preferred or python is located 
# outside of or named differently from /usr/bin/python

$ python swapshop.py -d ~/Remote/Shows/Supernatural/Season\ 10/
```
[Arguments for changing launch behavior.](#arguments)

### File selection screen ass

![Screenshot of the file selector](/screenshots/file_selector.png)
The controls are at the bottom of the file selector. Every chain of files being moved has an origin and usually is completed by circling back to the origin. 

In the odd case you have a missing file or a file that doesn't belong, you can always break the chain and the last file will be appended with `.untitled` so you can fix it later.
> [!NOTE]
> If I use this tool in the future I might add the ability to rename orphaned/`.untitled` files.

### Paginated results

![Screenshot of `/usr/bin` paginated](/screenshots/paged_selector.png)
If there are multiple pages, there will be options at the top right for going to the next, previous, and jumping to a specific page.

### Change confirmation

![Screenshot of the change confirmation window](/screenshots/change_confirmation.png)
This list is generated with the same list used dictate how files are moved and in what order. If any of the logic changes for processing file order, this page should change too.

## Arguments

| Arguments | Description |
|-----------|-------------|
| `-n` | No suffix will be used to filter out files. All files in folder will be shown |
| `-d` | Which directory to point to. If no directory is given, the directory you launched the program in will be used. |
| `-f` | Define a file extension as a filter. If none is given `.mkv` will be used by default |
