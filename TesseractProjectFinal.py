import pygame
import numpy as np
import sys

# ------- CONSTANTS ------- #
WIDTH,HEIGHT=800,800
ASPECT_RATIO=WIDTH/HEIGHT

ROT_SPEED_CONTROL = 0.01
MOVE_SPEED_CONTROL = 0.4

#For projecting 4D to 3D
W_DISTANCE = 5

# ------- CLASS FOR 4D OBJECTS ------- #
class Object4D:

    #Initialize self.vertices and selddf.edges based on passed np arrays
    #Adds the last homogeneous coordinate automatically
    #Also defines self.center (either by passed point or centroid)
    def __init__(self,vertices,edges,center=None):
        self.vertices=np.hstack((vertices,np.ones((vertices.shape[0],1))))
        self.edges=edges
        if center!=None:
            self.center=np.hstack((center,np.array([1])))
        else:
            #we use the centroid as the center
            self.center=np.mean(self.vertices,axis=0)

    #Translates vertices and center
    def translate(self,x,y,z,w):
        translationMatrix=np.array([[1,0,0,0,x],
                                    [0,1,0,0,y],
                                    [0,0,1,0,z],
                                    [0,0,0,1,w],
                                    [0,0,0,0,1]])
        for i in range(len(self.vertices)):
            self.vertices[i]=translationMatrix@self.vertices[i]
        self.center=translationMatrix@self.center

    def scale(self,f):
        c0=self.center[0]
        c1=self.center[1]
        c2=self.center[2]
        c3=self.center[3]
        self.translate(-c0,-c1,-c2,-c3)
        scaleMatrix=np.diag([f,f,f,f,1])
        for i in range(len(self.vertices)):
            self.vertices[i]=scaleMatrix@self.vertices[i]
        self.translate(c0,c1,c2,c3)

    def rotate(self,xyAng=0,xzAng=0,xwAng=0,yzAng=0,ywAng=0,zwAng=0):
        if xyAng:
            self.rotateXY(xyAng)
        if xzAng:
            self.rotateXZ(xzAng)
        if xwAng:
            self.rotateXW(xwAng)
        if yzAng:
            self.rotateYZ(yzAng)
        if ywAng:
            self.rotateYW(ywAng)
        if zwAng:
            self.rotateZW(zwAng)

    # ---- six rotation planes (5x5) ----
    def rotateXY(self,ang):
        c0=self.center[0]
        c1=self.center[1]
        c2=self.center[2]
        c3=self.center[3]
        self.translate(-c0,-c1,-c2,-c3)
        c,s=np.cos(ang),np.sin(ang)
        rotationMatrix=np.array([[c,-s,0,0,0],
                                 [s,c,0,0,0],
                                 [0,0,1,0,0],
                                 [0,0,0,1,0],
                                 [0,0,0,0,1]])
        for i in range(len(self.vertices)):
            self.vertices[i]=rotationMatrix@self.vertices[i]
        self.translate(c0,c1,c2,c3)

    def rotateXZ(self,ang):
        c0=self.center[0]
        c1=self.center[1]
        c2=self.center[2]
        c3=self.center[3]
        self.translate(-c0,-c1,-c2,-c3)
        c,s=np.cos(ang),np.sin(ang)
        rotationMatrix=np.array([[c,0,-s,0,0],
                                 [0,1,0,0,0],
                                 [s,0,c,0,0],
                                 [0,0,0,1,0],
                                 [0,0,0,0,1]])
        for i in range(len(self.vertices)):
            self.vertices[i]=rotationMatrix@self.vertices[i]
        self.translate(c0,c1,c2,c3)

    def rotateXW(self,ang):
        c0=self.center[0]
        c1=self.center[1]
        c2=self.center[2]
        c3=self.center[3]
        self.translate(-c0,-c1,-c2,-c3)
        c,s=np.cos(ang),np.sin(ang)
        rotationMatrix=np.array([[c,0,0,-s,0],
                                 [0,1,0,0,0],
                                 [0,0,1,0,0],
                                 [s,0,0,c,0],
                                 [0,0,0,0,1]])
        for i in range(len(self.vertices)):
            self.vertices[i]=rotationMatrix@self.vertices[i]
        self.translate(c0,c1,c2,c3)

    def rotateYZ(self,ang):
        c0=self.center[0]
        c1=self.center[1]
        c2=self.center[2]
        c3=self.center[3]
        self.translate(-c0,-c1,-c2,-c3)
        c,s=np.cos(ang),np.sin(ang)
        rotationMatrix=np.array([[1,0,0,0,0],
                                 [0,c,-s,0,0],
                                 [0,s,c,0,0],
                                 [0,0,0,1,0],
                                 [0,0,0,0,1]])
        for i in range(len(self.vertices)):
            self.vertices[i]=rotationMatrix@self.vertices[i]
        self.translate(c0,c1,c2,c3)

    def rotateYW(self,ang):
        c0=self.center[0]
        c1=self.center[1]
        c2=self.center[2]
        c3=self.center[3]
        self.translate(-c0,-c1,-c2,-c3)
        c,s=np.cos(ang),np.sin(ang)
        rotationMatrix=np.array([[1,0,0,0,0],
                                 [0,c,0,-s,0],
                                 [0,0,1,0,0],
                                 [0,s,0,c,0],
                                 [0,0,0,0,1]])
        for i in range(len(self.vertices)):
            self.vertices[i]=rotationMatrix@self.vertices[i]
        self.translate(c0,c1,c2,c3)

    def rotateZW(self,ang):
        c0=self.center[0]
        c1=self.center[1]
        c2=self.center[2]
        c3=self.center[3]
        self.translate(-c0,-c1,-c2,-c3)
        c,s=np.cos(ang),np.sin(ang)
        rotationMatrix=np.array([[1,0,0,0,0],
                                 [0,1,0,0,0],
                                 [0,0,c,-s,0],
                                 [0,0,s,c,0],
                                 [0,0,0,0,1]])
        for i in range(len(self.vertices)):
            self.vertices[i]=rotationMatrix@self.vertices[i]
        self.translate(c0,c1,c2,c3)

    def projectTo3D(self,vertex):
        x,y,z,w,h=vertex
        denom=W_DISTANCE-w  #Const defined up top
        if abs(denom)<0.000001:
            denom=0.000001
        factor=1/denom
        #Return 3D homogeneous coordinates
        return np.array([x*factor,y*factor,z*factor,1])

    def drawSelf(self,screen,WIDTH,HEIGHT,drawingTransformation):
        #Transform from 4D to 3D
        firstProjected=[]
        for vertex in self.vertices:
            firstProjected.append(self.projectTo3D(vertex))

        #Same as before (cube)
        transformed=[]
        for vertex in firstProjected:
            transformed.append(drawingTransformation@vertex)

        #Same as before again (perspective projection)
        projected=[]
        for vertex in transformed:
            scale=vertex[3]
            if scale<0.000001:
                projected.append(None)  #Behind camera
                continue
            projected.append((int((vertex[0]/scale*0.5+0.5)*WIDTH),int((vertex[1]/scale*0.5+0.5)*HEIGHT)))

        #Same as before once again (draw edges)
        for i,j in self.edges:
            p1=projected[i]
            p2=projected[j]
            if p1==None or p2==None: #Behind camera...
                continue
            pygame.draw.line(screen,(0,0,0),p1,p2,3)

# ------- CAMERA ------- #
cameraPos=np.array([0.0,0.0,0.0])
cameraRotX=0
cameraRotY=0

def inverseCamera():
    c,s=np.cos(cameraRotX),np.sin(cameraRotX)
    rotationX=np.array([[1,0,0,0],
                          [0,c,-s,0],
                          [0,s,c,0],
                          [0,0,0,1]])

    c,s=np.cos(cameraRotY),np.sin(cameraRotY)
    rotationY=np.array([[c,0,-s,0],
                          [0,1,0,0],
                          [s,0,c,0],
                          [0,0,0,1]])
    inverseRotation=rotationY@rotationX
    inverseTranslation=np.array([[1,0,0,-cameraPos[0]],
                                   [0,1,0,-cameraPos[1]],
                                   [0,0,1,-cameraPos[2]],
                                   [0,0,0,1]])
    return inverseRotation@inverseTranslation

#IMPORTANT: fov is in degrees
def cameraPerspective(fov,aspect,znear,zfar):
    fovRad=np.radians(fov)  #Convert fov from degrees to radians
    f=np.tan(fovRad/2)
    projectionMatrix=np.array([[1/(aspect*f),0,0,0],
                               [0,1/f,0,0],
                               [0,0,zfar/(zfar-znear),-znear*zfar/(zfar-znear)],
                               [0,0,1,0]])
    return projectionMatrix

projectionMatrix=cameraPerspective(90,ASPECT_RATIO,0.1,100.0)

# ------- TESSERACT ------- #

#Set up vertices
tesseractVertices = []
for x in (-1,1):
    for y in (-1,1):
        for z in (-1,1):
            for w in (-1,1):
                tesseractVertices.append([x,y,z,w])
tesseractVertices=np.array(tesseractVertices)

tesseractEdges=[]
for i,v1 in enumerate(tesseractVertices):
    for j in range(i+1,len(tesseractVertices)):
        v2=tesseractVertices[j]
        if np.sum(v1!=v2)==1: #One diff coord
            tesseractEdges.append((i,j))

tesseract=Object4D(tesseractVertices,tesseractEdges,center=[0,0,0,0])

tesseract.scale(1)
tesseract.translate(0,0,-8,0)
tesseract.rotateXW(12)
tesseract.rotateYW(16)

# ------- PYGAME SETUP HERE ------- #
pygame.init()
screen=pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("4D Tesseract Rotation Demo")
clock=pygame.time.Clock()

# ------- CONTROL HERE ------- #

running=True

while running:
    #Exit if necessary
    for event in pygame.event.get():
        if event.type==pygame.QUIT:
            running=False

    dt=clock.tick(60) / 1000.0

    dt=clock.tick(60) / 1000

    # ------- CAMERA TRANSFORMATIONS ------- #
    keys=pygame.key.get_pressed()

    forward=np.array([np.sin(cameraRotY),0,np.cos(cameraRotY)])

    right=np.array([np.cos(cameraRotX),0,-np.sin(cameraRotX)])

    #Translations
    if keys[pygame.K_w]:
        cameraPos+=forward*MOVE_SPEED_CONTROL
    if keys[pygame.K_s]:
        cameraPos-=forward*MOVE_SPEED_CONTROL
    if keys[pygame.K_a]:
        cameraPos-=right*MOVE_SPEED_CONTROL
    if keys[pygame.K_d]:
        cameraPos+=right*MOVE_SPEED_CONTROL
    if keys[pygame.K_q]:
        cameraPos[1]+=MOVE_SPEED_CONTROL
    if keys[pygame.K_e]:
        cameraPos[1]-=MOVE_SPEED_CONTROL

    #Rotations
    if keys[pygame.K_LEFT]:
        cameraRotY-=ROT_SPEED_CONTROL
    if keys[pygame.K_RIGHT]:
        cameraRotY+=ROT_SPEED_CONTROL
    if keys[pygame.K_UP]:
        cameraRotX-=ROT_SPEED_CONTROL
    if keys[pygame.K_DOWN]:
        cameraRotX+=ROT_SPEED_CONTROL

    screen.fill((255,255,255))

    tesseract.rotate(zwAng=dt*0.4,xwAng=dt*0.7,ywAng=dt*0.5)

    view=inverseCamera()
    drawingTransformation=projectionMatrix@view

    #DRAW THE TESSERACT :D
    tesseract.drawSelf(screen,WIDTH,HEIGHT,drawingTransformation)

    pygame.display.flip()

pygame.quit()
sys.exit()
