# GFP-Colocalization-Analysis


## Installation

### Installing pipx
The best way to use this software without downloading the repository and setting up the dependencies yourself is to install `pipx`. This process will be dependent on your operating system. You should follow the installation instructions for your operating system found at the links below. The page linked will shoow all operating systems, but the link will highlight the relevant header.

| Operating System | Directions | 
| :---- | :--: |
| MacOS            | [follow these instructions to install `pipx`](https://pipx.pypa.io/latest/how-to/install-pipx.html#macos) | 
| Windows            | [follow these instructions to install `Scoop`](https://scoop.sh/), then [follow these instructions to install `pipx`](https://pipx.pypa.io/latest/how-to/install-pipx.html#windows) | 
| Linux            | [follow these instructions to install `pipx`](https://pipx.pypa.io/latest/how-to/install-pipx.html#linux) | 

### Installing the Repository
Run in your terminal where `pipx` is installed:
```
pipx install git+https://github.com/MalloryMiller/GFP-Colocalization-Analysis.git
```
Next, run 
```
gfpcoloc -h
```
If typing this shows you a message that has `Calculates area ratio of GFP that overlaps mCherry flourescent regions to the total detected GFP signal.` near the beginning, the installation was succcessful.


### Updating this program

If you need to update your installation (due to a bug fix or other update), type the following command in your terminal. Until you run this, your version will not be updated. 
```
pipx upgrade gfpcoloc
```
If you do not know what version you have installed and would like to find out, type this in your terminal and check what three numbers follow the bolded `GFPcoloc` package name:
```
pipx list
```


## Program Use

### Input Files
This analysis requires two images, one (in black and red) that shows flourescence of the nuclei and one (in black and green) that shows GFP flourescence. These two images should be saved as PNGs. The names of the files should include the words 'red' and 'green' respectively so that the program can identify them. 'r' and 'g' can also be used instead, but be sure that no other potentially conflicting information (like the letter g in the red file's name) is recorded in the name. Numbers or any other letters are permitted in both.

These two images should be put in a folder together. Give this folder an identifyable/unique name so that you know what data it contains. The folder name may contain 'r' or 'g', that restriction only applies to the PNG files. This folder containing your pair of images is your `INPUT_DIRECTORY`. Each pair of images you work should have their own folder. If you would like to run this program on multiple different pairs simultaneously, you can place all of your folders into another parent folder and use that parent folder as your `INPUT_DIRECTORY` instead. The structure of your folders may be as convoluted as you would like, but it is vital that multiple image pairs are not in the exact same folder. It is not recommended to use this parent folder for anything else as files may be added or removed in an unsafe manner if this is the case.

### Simple Program Use
First, you must find the path to your `INPUT_DIRECTORY`. This will depend on your operating system, but first you should locate the folder you have created in your file explorer.

| Operating System | Directions | 
| :-- | :--: |
| MacOS            | Follow [this guide](https://osxdaily.com/2015/11/05/copy-file-path-name-text-mac-os-x-finder/) | 
| Windows          | Right click, choose "Copy as path" | 
| Linux            | Right click, choose "Copy" | 


The simplest way to run this program after setting up and ascertaining your `INPUT_DIRECTORY` is to run 
```
gfpcoloc INPUT_DIRECTORY
```
where `INPUT_DIRECTORY` has been replaced with the path you had copied. Some terminals add excess characters when pasting information into them, so be certain that it is pasted correctly or type out the contents of what you copied manually. This program does work with relative paths if you prefer and understand using them, but for ease of instruction copying the full path is more consistent.

### More Controls
The above code will work, but you will need to double check and tune the detection thresholds used to ensure quality and accuracy. The table below shows different options and what they do. For instance, running
```
gfpcoloc -h
```
will reguritate the following information on all available options. 


| Option | Description |
| :----: | :--------- |
| -h, --help | |
| -o OUTPUT, --output OUTPUT | Creates a seperate, new file path for all outputs you create. By default this will be the same as your `INPUT_DIRECTORY`.|
| -r RED, --red RED | 0-255 threshhold for the red RGB value of nuclei. |
| -g GREEN, --green GREEN | 0-255 threshhold for the green RGB value of GFP. |
| -sf SIZEFILTER, --sizefilter SIZEFILTER | Filter out small green objects that are likely to be noise by removing objects under this size in pixles. By default, this is 4. |
| -c, --clear | clears previously calculated results in the scope you are building new results. This is done by culling all files that include the phrase `'_RESULT'`. **WARNING: This option will remove files. To avoid unintended data loss be sure that no sensitive files with `_RESULT` in the name exist anywhere within the given `INPUT_DIRECTORY` or `OUTPUT` (if an `OUTPUT` is provided).** |
| -s, --single | Does not search by nucleus for individual GFP units to calculate stats for, rather sums pixle stats across the image and reports as such. Gives less data (unless the image only contains a single cell), but runs significantly faster. |


When two different options shown are seperated by a comma, this means you can use either the shortened version with a single dash or the longer version with two dashes. Both will have the same effect, and you should only use one at a time. 
Capitalized words should be replaced with your desired value. For instance, running
```
gfpcoloc INPUT_DIRECTORY -r 40 -g 50
```
Will run through everything in your `INPUT_DIRECTORY` using 40 as the red color threshold for the nuclei and 50 as the GFP color threshold. Using the longer version of the option name this same command would be,
```
gfpcoloc INPUT_DIRECTORY --red 40 --green 50
```


## Output Files

### Naming Convention

Output files will be generated in the same folder that the image pairs being analyzed were found unless the -o/--output flag was used to specify a different location. If you use the output flag, all files generated will be dumped into that folder.

Every file begins with a series of identifiers that represent the settings you used when you generated that file. This format is 
`g{GREEN}_r{RED}_sf{SIZEFILTER}_s{SINGLE}` 
where the capitalized words and their respective curly brackets would be replaced with the respective settings that were used. For instance, running

For instance, the file name `g50_r60_sf30_sFalse_330_intersection_RESULT.png` tells us that the green threshold was 50, the red threshold was 60, the size filter was 30 (a little high), it was not done in single cell mode, and that the folder this pair of images was placed in (which should be identifying as well) was titled `330`. the rest of the file name, `intersection_RESULT.png`,  tells us what part of the final result the file contains. For a list of all the kinds of files that will be generated for each image pair along with descriptions of what those files should contain, see the following section.


### File Descriptions

| File | Description  |
| :----: | :--------- |
| `red_RESULT.png`          | This image shows the nuclei space identified by your threshold in red. Pixles where the Red RGB channel is greater than your threshold will be included in red, other pixles appear transparent. Pixles are evaluated individually. Then, groups of pixels that don't met your set SIZEFILTER in pixel cout are removed. |
| `green_RESULT.png`        | This image shows the GFP identified by your threshold in green. Pixles where the Green RGB channel is greater than your threshold will be included in green, other pixles appear transparent. Pixles are evaluated individually. Then, groups of pixels that don't met your set SIZEFILTER in pixel cout are removed. Set SIZEFILTER to 0 to see the unfiltered classification. |
| `red_NOSIZEFILTER_RESULT.png`          | This image shows the nuclei space identified by your threshold in red. Pixles where the Red RGB channel is greater than your threshold will be included in red, other pixles appear transparent. Pixles are evaluated individually.  This file includes all pixels above the provided threshold, not only ones that exceed the SIZEFILTER. It is only kept for reference to see how much affect the SIZEFILTER has on the evaluated image. |
| `green_NOSIZEFILTER_RESULT.png`        | This image shows the GFP identified by your threshold in green. Pixles where the Green RGB channel is greater than your threshold will be included in green, other pixles appear transparent. Pixles are evaluated individually. This file includes all pixels above the provided threshold, not only ones that exceed the SIZEFILTER. It is only kept for reference to see how much affect the SIZEFILTER has on the evaluated image. |
| `intersection_RESULT.png` | This image shows the intersections beetween the nuclei and GFP in yellow, other pixles appear transparent.  |
| `COMBO_RESULT.png`        | This image shows `red_RESULT.png`, `green_RESULT.png`, and  `intersection_RESULT.png` layered on top of eachother to create a more complete view of where they intersect. |
| `COMBO_ID_RESULT.png`     | This image is the same as `COMBO_RESULT.png`, but with ID numbers overlaid on top that correspond to the IDs listed in `numerical_RESULT.csv`. This is to identify what rows correspond to what GFP-identified areas. |
| `og_red_ID_RESULT.png`     | This is the original, unedited red nuclei image file used for the analysis but with ID numbers overlaid on top that correspond to the IDs listed in `numerical_RESULT.csv`. This is to identify what rows correspond to what GFP-identified areas. |
| `og_green_ID_RESULT.png`     | This is the original, unedited GFP image file but with ID numbers overlaid on top that correspond to the IDs listed in `numerical_RESULT.csv`. This is to identify what rows correspond to what GFP-identified areas. |
| `numerical_RESULT.csv`    | This CSV file can be loaded into the spreadsheet editor of your choosing and contains pixle count information for every seperate identified GFP area. See the following section for more information.|


### CSV Column Details

For more information about the output `numerical_RESULT.csv` file, refer to the following table.

| `numerical_RESULT.csv` Column | Description | 
| :----: | :--------- |
| ID | A unique, numbered ID to identify a given GFP area. Refer to the `COMBO_ID_RESULT.png` file to ascertain what area is being referenced by any given row. | 
| Area | How many pixles are connected to eachother in this GFP area. | 
| Overlap Area | How many pixles within this GFP area are also in a nucleus. | 
| Ratio |  $\frac{\text{Overlap Area}}{\text{Area}}$ for this individual area. | 
| Anchor X | An X position of an (X, Y) location that is part of this area. This is used to place the lables on the `COMBO_ID_RESULT.png` image. | 
| Anchor Y | A Y position of an (X, Y) location that is part of this area. This is used to place the lables on the `COMBO_ID_RESULT.png` image. | 