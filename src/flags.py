import argparse

def parse_args():
    parser = argparse.ArgumentParser(description="Calculates area ratio of GFP that overleaps mCherry flourescent regions to the total detected GFP signal.")
    
    parser.add_argument("input_file", help="Path to the folder of input files")
    
    parser.add_argument("-o", "--output", type=str, default=None, help="Output file path")
    
    parser.add_argument("-r", "--red", type=int, default=None, help="0-255 threshhold for the red RGB value")
    parser.add_argument("-g", "--green", type=int, default=None, help="0-255 threshhold for the green RGB value")

    parser.add_argument("-sf", "--sizefilter", type=int, default=4, help="Filter out small red objects that are unlikely to be nuclei by removing objects under this size in pixles")

    parser.add_argument("-c", "--clear", dest='clear', action='store_true', help="clears previously calculated results in the scope you are building new results. This is done by culling all files that include the phrase '_RESULT'.")
    parser.add_argument("-s", "--single", dest='single', action='store_true', help="Does not search by nucleus for individual cells to calculate stats for, rather treats the image as if it has only one cell in it and reports as such. Runs significantly faster.")
    parser.set_defaults(clear=False, single=False)
    
    return parser.parse_args()