"""Arrange this project in millimetres. The studio supplies the Blender primitives."""
PART = ROOT / "parts" / "tool_precision_screwdriver_version_3_precision_screwdriver_3_5_mm_diameter_bit_main"


def arrange(**kwargs):
    bench(238)
    cache=ROOT/"build/showcase"
    for name in ("body","key","cradle","lifter","insert","cap","ink","bit","bearing"):
        shade="steel" if name in ("bit","bearing") else "black" if name in ("key","ink") else "teal"
        mesh(cache/(name+".stl"),shade,(-27,0,10.4),(0,90,0))
    hardware("cs16",(72.85,0,10.4),(0,90,0),"black")
    hardware("cs6",(31,0,3.9),(180,0,0),"black")
    box("Test strip","oak",(-84,0,6),(15,65,12),1)
    for j in range(4):
        hardware("cap12",(-84,-22+j*15,12),shade="black")
    for j in range(3):
        mesh(cache/"bit.stl","steel",(-16,22+j*9,3.6),(0,90,0))
    camera(241,(-3,3,8),(.38,-1.7,1.24))
