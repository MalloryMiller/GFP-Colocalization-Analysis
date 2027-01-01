from PIL import ImageDraw, Image
import numpy as np
from pathlib import Path

class DataManager:
    def __init__(self, img, output, sn, size_filter=4):
        self.ym = []
        self.img = img.copy()
        self.output = output

        self.width = img.size[0]
        self.length = img.size[1]
        self.single_analysis = sn

        self.x = 0
        self.y = 0

        self.SIZE_FILTER = size_filter

        self.key = {
            'bg': (0),
            'done': (10)
        }



    def scan_img(self, cropped_edges=True):
        mask = Image.new("L", self.img.size, color=(0))
        while self.next_item():
            grabbed_region, min_xs, max_xs, min_ys, max_ys = self.get_region(lambda color: color != self.key['bg'] and color != self.key['done'])
            if cropped_edges and (min_ys <= 0 or min_xs <= 1 or max_xs >= self.width-1 or max_ys >= self.length-1):
                continue

            if len(grabbed_region) > self.SIZE_FILTER:
                self.ym.append({
                    'id': len(self.ym)+1,
                    'anchor': [self.x, self.y],
                    'positions': grabbed_region,
                    'minx': min_xs,
                    'maxx': max_xs,
                    'miny': min_ys,
                    'maxy': max_ys
                })

                self.flood_fill(grabbed_region, 255, different_img=mask)
            #self.img.save(str(self.output)+f'/stuff/{len(self.ym)}.png')
        return mask

    
    def add_overlap(self, intersection_img, i):
        overlap = []
        data = intersection_img.load()
        for p in self.ym[i]['positions']:
            c = data[p[0], p[1]]
            if c[3] == 0:
                continue
            else:
                overlap.append(p)
        
        self.ym[i]['overlap'] = overlap
        

    def write_output(self):
        content = 'ID,Area,Overlap Area,Ratio,Anchor X, Anchor Y\n'
        for x in self.ym: 
            area = len(x['positions'])
            overlap_area = len(x['overlap'])
            content+=f'{x["id"]},{area},{overlap_area},{overlap_area / area},{x["anchor"][0]},{x["anchor"][1]}\n'

                
        with open(Path(self.output) / self.single_analysis.create_result_fname('numerical', type='csv'), mode="w", newline="", encoding="utf-8") as file:
            file.write(content)




    def label_img(self, img):
        draw = ImageDraw.Draw(img)
        for s in self.ym:
            draw.text((s['anchor'][0], s['anchor'][1]), str(s['id']), (255,255,255), anchor='mm',
                        stroke_width=2,
                        stroke_fill="black",)

        
        

    def move_cursor(self, ignore_color, x_start, y_start, x_end, y_end, reset_lines = False):
        '''
        returns the coordinates of the next pixel that is not an ignore_color in self.img

        When True, reset_lines will reset the x value to 0 insteaed of x_start when it reaches the end of a row.
        This is appropriate for when the function is intending to search the entire image rather than
        a square region. When set to False, it will only search that smaller region for the next pixel.
        '''

        x = x_start
        y = y_start

        cur  = None


        while ignore_color(cur) or cur == None: # will run once since cur = None
            x += 1

            if x == x_end:
                if y == y_end - 1: # end reached, False means no more items
                    return False, x, y
                
                if reset_lines:
                    x = 0
                else:
                    x = x_start

                y += 1
            cur = self.img.getpixel([x, y])
        
        return True, x, y # item found at [x, y]



    def next_item(self):
        '''
        Moves self.x and self.y to the next black (unvisited) coordinate in self.img
        '''

        status, self.x, self.y = self.move_cursor(lambda color: color == self.key['bg'] or color == self.key['done'],
                                                  self.x, self.y,
                                                  self.width, self.length,
                                                  reset_lines=True)
        
        return status
    

    

    def flood_fill(self, to_change, color, different_img = None):
        '''
        Fills all of the pixels in the array to_change with 
        the given color
        '''

        if different_img == None:
            data = self.img.load()
        else:
            data = different_img.load()
        for i, x in enumerate(to_change):
            data[x[0], x[1]] = color
        return

    

    def get_region(self, desired_color):
        '''
        identifies the potential cell region at coordinate
        (x, y) and returns the pixels it includes its height
        and its width.
        '''
        x = self.x
        y = self.y

        current = []
        xs = []
        ys = []
        Q=[]

        Q.append([x,y])
        
        
        while Q:

            cur = Q.pop(0) # format of [x, y]

            if desired_color(self.img.getpixel((cur[0], cur[1]))):

                current.append(cur)
                xs.append(cur[0])
                ys.append(cur[1])
                data = self.img.load()
                data[cur[0], cur[1]] = self.key['done']

                self.Q_around(cur[0], cur[1], Q)

        return current, min(xs), max(xs), min(ys), max(ys)


    

    def Q_pixel(self, x, y, Q):
        '''
        Queues a coordinate (x, y) in Q only if the spot is valid 
        (exists within the size of the image and passes validate_color).

        validate_color must be a function which takes in a color and returns a boolean.
        Pixels with colors that return True from this function will be Queued in Q, False ones will be ignored.
        '''

        if x >= 0 and x < self.width and y >= 0 and y < self.length:
            Q.append((x, y))




    def Q_around(self, x, y, Q, corners=True):
        '''
        Queues the four pixles around the given coordinate (x, y) in Q for a 
        flood filling affect.
        '''

        self.Q_pixel(x, y-1, Q)
        self.Q_pixel(x+1, y, Q)
        self.Q_pixel(x, y+1, Q)
        self.Q_pixel(x-1, y, Q)

        if corners:
            self.Q_pixel(x-1, y-1, Q)
            self.Q_pixel(x+1, y+1, Q)
            self.Q_pixel(x-1, y+1, Q)
            self.Q_pixel(x+1, y-1, Q)

        return Q

class SingleDataManager(DataManager):
    def __init__(self, img, output, sn):
        self.img_arr = img

        img = Image.fromarray(img)
        super().__init__(img, output, sn)


    def scan_img(self):
        area = self.img_arr.flatten().sum()
        self.ym.append({
            'id': len(self.ym)+1,
            'anchor': [self.width // 2, self.length //2],
            'positions': [[1, 1]]*area,
            'minx': 0,
            'maxx': self.width,
            'miny': 0,
            'maxy': self.length
        })

    def directly_add_overlap(self, area):
        
        self.ym[0]['overlap'] = [1] * area