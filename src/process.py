from pathlib import Path
from PIL import Image, ImageOps, ImageChops
#import matplotlib.pyplot as plt
import numpy as np
import os
from datamanager import *

#from rich.progress import track
#import time


class Analysis():
    def __init__(self, input_folder, output_folder, r_thresh, g_thresh, clear=False, size_filter=4, single_cell=False):
        self.input = input_folder
        self.output = output_folder
        self.r_thresh = r_thresh
        self.g_thresh = g_thresh
        self.children = []



        if clear and self.output != None:
            for i in Path(self.output).iterdir():
                if i.is_file():
                    if '_RESULT' in i.name:
                        os.remove(Path(i.resolve()))

        if self.output is None:
            self.output = self.input
        else:
            self.initialize_folder(self.output)

        potential_targets = {'red_file': None, 'green_file': None, 'output_folder': self.output, 'label': str(Path(Path(self.input).resolve()).name),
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


    def initialize_folder(self, dir):
        Path(dir).mkdir(parents=True, exist_ok=True)






class SingleAnalysis:
    def __init__(self, output_folder, red_file, green_file, r_thresh, g_thresh, label = '', size_filter=4, single_cell=False):
        self.output_folder =  output_folder
        self.red_file = red_file
        self.green_file = green_file
        self.r_thresh = r_thresh
        self.g_thresh = g_thresh
        self.size_filter = size_filter
        self.label = label
        self.single_cell = single_cell

        if r_thresh == None:
            calr = ThresholdCalibration(red_file, 'R', self.size_filter, self.single_cell)
            self.r_thresh = calr.calibrate()
        if g_thresh == None:
            calg = ThresholdCalibration(green_file, 'G', self.size_filter, self.single_cell)
            self.g_thresh = calg.calibrate()

        self.saved_layers = {}
        #print(red_file, green_file, r_thresh, g_thresh)


        green_img = Image.open(green_file).convert("RGB")
        green_ch = green_img.getchannel('G')
        green = self.create_image_over_thresh(green_ch, self.g_thresh, 'green')

        red_img = Image.open(red_file).convert("RGB")
        red_ch = red_img.getchannel('R')
        red   = self.create_image_over_thresh(red_ch, self.r_thresh, 'red')

        intersection = red & green

        self.save_masked_image(intersection, green_ch.size, 'yellow', 'intersection')

        intersection_cnt = intersection.flatten().sum()
        red_cnt = red.flatten().sum()
        green_cnt = green.flatten().sum()

        ratio = intersection_cnt / green_cnt


        print('Intersection Count:\t', intersection_cnt)
        print('Red Count:\t\t', red_cnt)
        print('Green Count:\t\t', green_cnt)


        if single_cell:
            self.dataManager = SingleDataManager(green, self.output_folder, self)
            self.dataManager.scan_img()
            self.dataManager.directly_add_overlap(intersection_cnt)

        else:
            self.dataManager = DataManager(Image.fromarray(green), self.output_folder, self, size_filter=size_filter)
            self.dataManager.scan_img()

            intersection_img = Image.open(Path(self.output_folder) / self.create_result_fname("intersection"))

            for i in range(len(self.dataManager.ym)):
                self.dataManager.add_overlap(intersection_img, i)

        self.dataManager.write_output()


        self.combine_images([self.saved_layers['red'], self.saved_layers['green'], self.saved_layers['intersection']])

        print(ratio)
        print()


        self.dataManager.label_img(green_img)
        self.dataManager.label_img(red_img)
        green_img.save(Path (self.output_folder) / self.create_result_fname("og_green_ID"))
        red_img.save(Path (self.output_folder) / self.create_result_fname("og_red_ID"))




    def create_result_fname(self, label, type='png'):
        return f'g{self.g_thresh}_r{self.r_thresh}_sf{self.size_filter}_s{self.single_cell}_{self.label}_{label}_RESULT.{type}'


    def create_image_over_thresh(self, img, thresh, color, save=True):
        if (type(img) == str):
            img = Image.open(img)

        mask = np.asarray(img)
        mask = (mask > thresh).astype(np.uint8)*255

        if save and self.size_filter:
            self.save_masked_image(mask, img.size, color, color+"_NOSIZEFILTER")

        if self.size_filter and not self.single_cell:
            self.dataManager = DataManager(Image.fromarray(mask), self.output_folder, self, size_filter=self.size_filter)
            mask = np.asarray(self.dataManager.scan_img(False)) # only include objects that are big enough, but don't save anything ondisk

        if save:
            self.save_masked_image(mask, img.size, color, color)

        return mask


    def combine_images(self, image_list, label=False):
        img = Image.open(image_list[0])

        for x in range(1, len(image_list)):
            cur = Image.open(image_list[x])
            img.paste(cur, (0, 0), cur)
        img.save(Path(self.output_folder) / self.create_result_fname("COMBO"))


        self.dataManager.label_img(img)

        img.save(Path (self.output_folder) / self.create_result_fname("COMBO_ID"))



        


    def save_masked_image(self, mask, size, color, label):
        result = Image.new("RGBA", size, color=color)
        mask = Image.fromarray(mask).convert('L')
        result.putalpha(mask)

        #result = ImageChops.multiply(ones, mask)
        self.saved_layers[label] = (Path(self.output_folder) / self.create_result_fname(label))
        result.save(self.saved_layers[label])

        



class ThresholdCalibration(SingleAnalysis):
    def __init__(self, fname, channel, size_filter = 4, single_cell = False):
        self.fname = fname
        self.channel = channel
        self.img = Image.open(fname).convert("RGB").getchannel(channel)
        self.thresholds = np.arange(0, 256, 1)
        self.areas = []
        self.baseline = []
        self.differences = None
        self.differences_slope = None
        self.single_cell = True
        self.size_filter = size_filter
        self.output_folder = None


    def calibrate(self):
        for t in range(len(self.thresholds)):
            self.test_thresh(self.thresholds[t])
        self.generate_baseline()

        self.differences = np.array(self.areas) - np.array(self.baseline)
        self.differences_slope = np.abs(np.gradient(self.differences))

        picked = self.thresholds[np.argmin(self.differences_slope)]

        '''plt.close()

        plt.plot(self.thresholds, self.areas, label=Path(self.fname).name)
        plt.plot(self.thresholds, self.baseline, label=Path(self.fname).name + " Linear Expectation")
        plt.plot(self.thresholds, self.differences, label=Path(self.fname).name + " Difference")
        plt.axvline(x=picked, color='red', linestyle='--', linewidth=2, label='Threshold')

        plt.legend()
        plt.savefig(f'calibration_{self.channel}.pdf')'''

        print(f'{self.channel} Thresh found:', picked)

        return picked

    

    def generate_baseline(self, type='perp'):
        slope = (self.areas[0] - self.areas[-1]) / (-255)
        for t in self.thresholds:
            self.baseline.append((t*slope) + self.areas[0])

        

    def test_thresh(self, thresh):
        results = self.create_image_over_thresh(self.img.copy(), thresh, self.channel.lower(), False)
        self.areas.append(results.flatten().sum())

        


        