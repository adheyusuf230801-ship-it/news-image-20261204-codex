"""Deterministic newspaper artwork; Python standard library only."""
import struct
import zlib
import math
import os
import sys

W = H = 1024
PAPER = (247, 243, 232)
INK = (0, 0, 0)
RED = (195, 44, 39)
BLUE = (32, 80, 112)
GOLD = (225, 165, 42)
WHITE = (255, 255, 255)
GREEN = (41, 105, 73)
PIXELS = bytearray(bytes(PAPER) * (W * H))
# Each glyph is seven rows of five binary pixels, stored as hexadecimal masks.
FONT_DATA = {
'A':'0E11111F111111','B':'1E11111E11111E','C':'0E11101010110E',
'D':'1E11111111111E','E':'1F10101E10101F','F':'1F10101E101010',
'G':'0E11101711110F','H':'1111111F111111','I':'1F04040404041F',
'J':'0702020212120C','K':'11121418141211','L':'1010101010101F',
'M':'111B1515111111','N':'11191513111111','O':'0E11111111110E',
'P':'1E11111E101010','Q':'0E11111115120D','R':'1E11111E141211',
'S':'0F10100E01011E','T':'1F040404040404','U':'1111111111110E',
'V':'11111111110A04','W':'11111115151B11','X':'11110A040A1111',
'Y':'11110A04040404','Z':'1F01020408101F','0':'0E11131519110E',
'1':'040C040404040E','2':'0E11010204081F','3':'1E01010601011E',
'4':'02060A121F0202','5':'1F10101E01011E','6':'0E10101E11110E',
'7':'1F010204080808','8':'0E11110E11110E','9':'0E11110F01010E',
'.':'00000000000C0C',',':'00000000000C08',':':'000C0C000C0C00',
';':'000C0C000C0800','-':'0000001F000000',"'":'0C0C0800000000',
'!':'04040404040004','?':'0E110204040004','/':'01010204081010',
'(':'02040808080402',')':'08040202020408',' ':'00000000000000',
'$':'040F140E051E04',
}
FONT = {c: tuple(int(rows[i:i+2], 16) for i in range(0,14,2))
        for c, rows in FONT_DATA.items()}
TEXT_BOXES = []
ART_BOXES = []


def rect(x, y, w, h, color=INK):
    assert x >= 0 and y >= 0 and x+w <= W and y+h <= H
    row = bytes(color) * w
    for yy in range(y, y+h):
        offset = (yy*W+x)*3
        PIXELS[offset:offset+3*w] = row


def line(x1, y1, x2, y2, color=INK, width=2):
    steps = max(abs(x2-x1), abs(y2-y1), 1)
    for i in range(steps+1):
        x = round(x1+(x2-x1)*i/steps)
        y = round(y1+(y2-y1)*i/steps)
        rect(x, y, width, width, color)


def polygon(points, color=INK):
    for y in range(min(p[1] for p in points), max(p[1] for p in points)+1):
        crossings = []
        for a,b in zip(points, points[1:]+points[:1]):
            if (a[1] <= y < b[1]) or (b[1] <= y < a[1]):
                crossings.append(a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1]))
        crossings.sort()
        for i in range(0, len(crossings)-1, 2):
            x = math.ceil(crossings[i])
            end = math.floor(crossings[i+1])
            if end >= x:
                rect(x, y, end-x+1, 1, color)


def circle(cx, cy, r, color):
    for dy in range(-r, r+1):
        dx = math.isqrt(r*r-dy*dy)
        rect(cx-dx, cy+dy, 2*dx+1, 1, color)


def star(cx, cy, radius, color, points=5):
    vertices = []
    for i in range(points*2):
        angle = -math.pi/2+i*math.pi/points
        r = radius if i % 2 == 0 else radius*0.43
        vertices.append((round(cx+math.cos(angle)*r), round(cy+math.sin(angle)*r)))
    polygon(vertices, color)


def measure(s, scale):
    return max(0, len(s)*6-1)*scale


def text(s, x, y, scale, bounds, color=INK):
    assert s.isascii() and s == s.upper()
    box = (x, y, x+measure(s, scale), y+7*scale)
    assert bounds[0] <= box[0] and bounds[1] <= box[1]
    assert box[2] <= bounds[2] and box[3] <= bounds[3], (s, box, bounds)
    TEXT_BOXES.append((s, box))
    for n,c in enumerate(s):
        for yy, mask in enumerate(FONT[c]):
            for xx in range(5):
                if mask & (1 << (4-xx)):
                    rect(x+n*6*scale+xx*scale, y+yy*scale, scale, scale, color)


def block(lines, x, y, scale, bounds):
    for i,s in enumerate(lines):
        text(s, x, y+i*8*scale, scale, bounds)


def centered(s, y, scale):
    text(s, (W-measure(s,scale))//2, y, scale, (0,0,W,H))


def skyline(x, baseline, heights, bw=23, windows=False):
    for i,height in enumerate(heights):
        xx = x+i*(bw+4)
        rect(xx, baseline-height, bw, height)
        if windows:
            for wy in range(baseline-height+6, baseline-5, 12):
                rect(xx+6, wy, 4, 4, PAPER)
    line(x-4, baseline, x+len(heights)*(bw+4), baseline, width=3)


def china(x,y,w,h):
    rect(x,y,w,h,RED)
    star(x+21,y+20,12,GOLD)
    for dx,dy in [(42,9),(51,21),(50,36),(39,45)]:
        star(x+dx,y+dy,4,GOLD)


def korea(x,y,w,h):
    rect(x,y,w,h,BLUE)
    rect(x,y+11,w,h-22,WHITE)
    rect(x,y+16,w,h-32,RED)
    circle(x+30,y+h//2,17,WHITE)
    star(x+30,y+h//2,14,RED)


def draw():
    # Masthead and date.
    rect(24,16,976,4)
    centered('THE WORLD',34,6)
    line(44,54,300,54,width=2)
    line(724,54,978,54,width=2)
    centered('FRIDAY 4 DECEMBER 2026',100,4)
    rect(24,147,976,2)

    # Lead story: text and art occupy disjoint rectangles.
    rect(24,170,976,4)
    lead = (36,186,618,418)
    block(['KIM WRAPS UP','BEIJING VISIT'],36,191,4,lead)
    block(['FIRST STATE VISIT ENDS AFTER 21-GUN SALUTE',
           'AND TWO MEETINGS WITH XI; PYONGYANG',
           'BALANCES CHINA AND RUSSIA'],36,283,2,lead)
    rect(36,355,70,6,RED)
    block(['DIPLOMACY / EAST ASIA'],36,382,2,lead)
    text('KIM ALSO TOURS TIANJIN BEFORE HEADING HOME',36,404,2,lead)
    ART_BOXES.append((644,186,989,418))
    china(662,202,145,83)
    korea(831,202,145,83)
    line(659,200,659,348,width=3)
    line(828,200,828,348,width=3)
    skyline(650,405,[36,55,42,76,58,90,45,61,39,69,43],26,True)
    polygon([(770,316),(793,302),(816,316)], INK)
    rect(24,429,976,2)

    # Two-column row.
    rect(511,450,2,240)
    left = (36,461,493,575)
    block(['RUSSIA HITS UKRAINE','FOR THIRD DAY'],36,462,3,left)
    block(['FRESH STRIKES ON KYIV FOR A THIRD DAY',
           'AS NATO WARNS OF SPILLOVER RISK'],36,520,2,left)
    ART_BOXES.append((36,578,493,686))
    skyline(58,677,[37,57,44,68,45,60,38,53,72,44,56,31],30,True)
    star(176,608,28,RED,9)
    star(361,600,32,GOLD,9)
    star(361,600,16,RED,8)
    right = (534,461,988,575)
    block(['HOUSE PASSES EPSTEIN','FILES BILL II'],534,462,3,right)
    block(['419-4 VOTE LETS VICTIMS AND STATES SUE',
           'THE JUSTICE DEPARTMENT FOR THE FILES'],534,520,2,right)
    ART_BOXES.append((534,578,988,686))
    # Balanced beam and pans.
    rect(685,580,5,86)
    circle(687,585,7,INK)
    line(616,599,758,599,width=4)
    for cx in (621,752):
        line(cx,600,cx-24,637,width=2)
        line(cx,600,cx+24,637,width=2)
        polygon([(cx-28,638),(cx+29,638),(cx+19,650),(cx-17,650)],BLUE)
    polygon([(660,675),(672,663),(704,663),(718,675)],INK)
    # Gavel, with a short diagonal handle and flat striking block.
    polygon([(832,610),(845,598),(902,651),(891,664)],INK)
    polygon([(812,600),(837,578),(865,609),(840,631)],GOLD)
    line(815,601,838,581,width=4)
    line(840,626,861,608,width=4)
    rect(856,672,90,7)
    rect(869,662,64,9)
    rect(24,689,976,2)

    # Three columns; pictograms stay below their respective decks.
    rect(347,710,2,230)
    rect(675,710,2,230)
    b1=(36,716,331,867)
    block(['INDIA PASSES',"WOMEN'S",'RESERVATION','BILLS'],36,717,3,b1)
    block(['RAJYA SABHA VOTES 177-65',
           "FOR DELIMITATION AND", "WOMEN'S QUOTA"],36,817,2,b1)
    b2=(365,716,659,867)
    block(['STRONGEST EL','NINO ON RECORD'],365,717,3,b2)
    block(['UN: THE STRONGEST EL',
           'NINO EVER RECORDED',
           'SET TO PEAK IN',
           'DECEMBER-JANUARY'],365,783,2,b2)
    b3=(693,716,988,867)
    block(['UAE QUITS','SUDAN QUAD'],693,717,3,b3)
    block(['ABU DHABI WALKS OUT OF',
           'THE GROUP ON THE SUDAN',
           'WAR OVER STRATEGY SPLIT'],693,783,2,b3)
    ART_BOXES.extend([(36,875,331,936),(365,848,659,941),(693,848,988,941)])
    # Parliament and ballot box.
    polygon([(53,897),(140,877),(225,897)],INK)
    rect(54,900,170,5)
    for xx in range(63,218,22):
        rect(xx,907,8,22)
    rect(49,930,183,5)
    rect(253,901,62,34,BLUE)
    polygon([(253,901),(264,893),(305,893),(315,901)],INK)
    rect(272,897,24,3,PAPER)
    polygon([(270,879),(294,875),(299,897),(276,900)],PAPER)
    line(277,887,283,892,GREEN,2)
    line(283,892,291,881,GREEN,2)
    # Larger sun and waves; ocean width stays within the narrow column.
    circle(513,892,26,GOLD)
    for angle in range(0,360,45):
        a=angle*math.pi/180
        line(round(513+math.cos(a)*33),round(892+math.sin(a)*33),
             round(513+math.cos(a)*44),round(892+math.sin(a)*44),GOLD,4)
    rect(370,911,286,30,BLUE)
    for base in (916,932):
        for xx in range(373,653):
            yy=base+round(4.5*math.sin((xx-373)*math.pi/36))
            rect(xx,yy,1,3,PAPER)
    # Broken circular alliance: four flags and four interrupted arc segments.
    for start,end in [(12,65),(113,155),(202,245),(292,335)]:
        for deg in range(start,end):
            a=deg*math.pi/180
            circle(round(840+60*math.cos(a)),round(895+36*math.sin(a)),3,INK)
    # UAE, Saudi Arabia, Egypt and United States, enlarged by about 50%.
    rect(699,850,70,40,WHITE)
    rect(717,850,52,13,GREEN)
    rect(717,877,52,13,INK)
    rect(699,850,18,40,RED)
    rect(912,850,70,40,GREEN)
    rect(925,866,41,5,WHITE)
    rect(699,900,70,40,WHITE)
    rect(699,900,70,13,RED)
    rect(699,927,70,13,INK)
    rect(732,915,6,9,GOLD)
    rect(912,900,70,40,WHITE)
    for yy in range(900,940,6):
        rect(912,yy,70,3,RED)
    rect(912,900,31,21,BLUE)
    for xx in (918,928,939):
        for yy in (904,913):
            rect(xx,yy,2,2,WHITE)

    # Footer uses drawn dots so every rendered text string remains ASCII.
    rect(24,950,976,3)
    centered('WORLD BRIEFING',964,2)
    items = ['GUKESH DRAWS GAME 7 IN GENEVA',
             "QUAKE 5.5 HITS TURKEY'S CORUM PROVINCE",
             'UN SEEKS $2.8BN TO FIGHT HUNGER IN HORN OF AFRICA']
    total = sum(measure(s,1) for s in items)+32
    x=(W-total)//2
    for i,s in enumerate(items):
        text(s,x,997,1,(24,990,1000,1015))
        x += measure(s,1)
        if i < 2:
            circle(x+8,1000,2,INK)
            x += 16
    # Validate all text against other text and every reserved pictogram zone.
    def overlaps(a,b):
        return a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]
    for i,(s,box) in enumerate(TEXT_BOXES):
        assert not any(overlaps(box,art) for art in ART_BOXES), s
        assert not any(overlaps(box,other) for _,other in TEXT_BOXES[i+1:]), s


def chunk(kind, data):
    return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data)&0xffffffff)


def main():
    draw()
    raw=b''.join(b'\0'+PIXELS[y*W*3:(y+1)*W*3] for y in range(H))
    png=(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',W,H,8,2,0,0,0))
         +chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
    output=os.environ.get('MAKEFUN_OUTPUT_DIR','/output')
    os.makedirs(output,exist_ok=True)
    with open(os.path.join(output,'entry.png'),'wb') as f:
        f.write(png)
    print('Wrote entry.png: 1024x1024; text bounds and overlap checks passed.')


if __name__ == '__main__':
    main()
