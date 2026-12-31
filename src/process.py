from pathlib import Path
from PIL import Image, ImageOps, ImageChops
import numpy as np
import os
from datamanager import *




class Analysis():
    def __init__(self, input_folder, output_folder, r_thresh, g_thresh, clear=False, size_filter=4, single_cell=False):
        self.input = input_folder
        self.output = output_folder
        self.r_thresh = r_thresh
        self.g_thresh = g_thresh
        self.children = []


        if self.output is None:
            self.output = self.input

        potential_targets = {'red_file': None, 'green_file': None, 'output_folder': self.output,
                             'r_thresh': self.r_thresh, 'g_thresh': self.g_thresh, 'size_filter':size_filter, 'single_cell':single_cell}
        
        for i in Path(self.input).iterdir():
            if i.is_file():
                if '_RESULT' in i.name:
                    if clear:
                        os.remove(Path(i.resolve()))
                    continue

                if i.name.split('.')[-1] == 'png':
                    if 'gr' in i.name.lower():
                        potential_targets['green_file'] = str(i.resolve())
                    elif 'r' in i.name.lower():
                        potential_targets['red_file'] = str(i.resolve())
                    elif 'g' in i.name.lower():
                        potential_targets['green_file'] = str(i.resolve())

            elif i.is_dir():
                self.children.append(Analysis(i, output_folder, r_thresh, g_thresh, clear=clear, size_filter=size_filter, single_cell=single_cell))

        if potential_targets['red_file'] is not None and potential_targets['green_file'] is not None:
            self.single_analysis = SingleAnalysis(**potential_targets)
        else:
            self.single_analysis = None






class SingleAnalysis:
    def __init__(self, output_folder, red_file, green_file, r_thresh, g_thresh, size_filter=4, single_cell=False):
        self.output_folder =  output_folder
        print(self.output_folder)
        self.red_file = red_file
        self.green_file = green_file
        self.r_thresh = r_thresh
        self.g_thresh = g_thresh

        self.saved_layers = []
        #print(red_file, green_file, r_thresh, g_thresh)


        green_img = Image.open(green_file).convert("RGB").getchannel('G')
        green = self.create_image_over_thresh(green_img, g_thresh, 'green')
        red_img = Image.open(red_file).convert("RGB").getchannel('R')
        red   = self.create_image_over_thresh(red_img,   r_thresh, 'red')

        intersection = red & green

        self.save_masked_image(intersection, green_img.size, 'yellow', 'intersection')

        intersection_cnt = intersection.flatten().sum()
        red_cnt = red.flatten().sum()
        green_cnt = green.flatten().sum()

        ratio = intersection_cnt / green_cnt


        print('Intersection Count:\t', intersection_cnt)
        print('Red Count:\t\t', red_cnt)
        print('Green Count:\t\t', green_cnt)


        if single_cell:
            self.dataManager = SingleDataManager(green, self.output_folder)

        else:
            self.dataManager = DataManager(Image.fromarray(green), self.output_folder, size_filter=size_filter)

        self.dataManager.scan_img()

        intersection_img = Image.open(str(self.output_folder)+f'/g{self.g_thresh}_r{self.r_thresh}_intersection_RESULT.png')

        for i in range(len(self.dataManager.ym)):
            self.dataManager.add_overlap(intersection_img,i)
        self.dataManager.write_output()

        self.combine_images(self.saved_layers)

        print(ratio)
        print()



    def create_image_over_thresh(self, img, thresh, color):
        if (type(img) == str):
            img = Image.open(img)
        mask = np.asarray(img)
        mask = (mask > thresh).astype(np.uint8)*255

        self.save_masked_image(mask, img.size, color, color)

        return mask


    def combine_images(self, image_list, label=False):
        img = Image.open(image_list[0])
        for x in range(1, len(image_list)):
            cur = Image.open(image_list[x])
            img.paste(cur, (0, 0), cur)
        img.save(str(self.output_folder)+f'/g{self.g_thresh}_r{self.r_thresh}_COMBO_RESULT.png')


        self.dataManager.label_img(img)

            
        img.save(str(self.output_folder)+f'/g{self.g_thresh}_r{self.r_thresh}_ID_COMBO_RESULT.png')






        


    def save_masked_image(self, mask, size, color, label):
        result = Image.new("RGBA", size, color=color)
        mask = Image.fromarray(mask).convert('L')
        result.putalpha(mask)

        #result = ImageChops.multiply(ones, mask)
        self.saved_layers.append(str(self.output_folder)+f'/g{self.g_thresh}_r{self.r_thresh}_{label}_RESULT.png')
        result.save(self.saved_layers[-1])

        




        