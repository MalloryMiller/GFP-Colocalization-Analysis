import argparse

def parse_args():
    parser = argparse.ArgumentParser(description="Calculates area ratio of GFP that overlaps mCherry flourescent regions to the total detected GFP signal.")
    
    parser.add_argument("input_file", help="Path to the folder of input files.")
    
    parser.add_argument("-o", "--output", type=str, default=None, help="Creates a seperate, new file path for all outputs you create. By default this will be the same as your INPUT_DIRECTORY.")
    
    parser.add_argument("-r", "--red", type=int, default=None, help="0-255 threshhold for the red RGB value of nuclei.")
    parser.add_argument("-g", "--green", type=int, default=None, help="0-255 threshhold for the green RGB value of GFP.")

    parser.add_argument("-sf", "--sizefilter", type=int, default=4, help="Filter out small green objects that are likely to be noise by removing objects under this size in pixles. By default, this is 4.")

    parser.add_argument("-c", "--clear", dest='clear', action='store_true', help="Clears previously calculated results in the scope you are building new results. This is done by culling all files that include the phrase '_RESULT' in relevant areas.")
    parser.add_argument("-s", "--single", dest='single', action='store_true', help="Does not search by nucleus for individual GFP units to calculate stats for, rather sums pixle stats across the image and reports as such. Gives less specific data (unless the image only contains a single cell), but runs significantly faster.")
    parser.set_defaults(clear=False, single=False, r=40, g=50)
    
    return parser.parse_args()