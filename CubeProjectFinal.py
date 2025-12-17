import pygame
import numpy as np
import sys

# ------- CONSTANTS ------- #
#Window size
WIDTH,HEIGHT=800,800

#Used for camera viewing window (and thats it oops)
ASPECT_RATIO=WIDTH/HEIGHT

ROT_SPEED_CONTROL=0.01
MOVE_SPEED_CONTROL=0.4


# ------- CLASS FOR 3D OBJECTS ------- #
class Object3D:

    #Initialize self.vertices and self.edges based on passed np arrays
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

    #Rotate shape by specified angles AROUND CENTER
    def rotate(self,xAng,yAng,zAng):
        #Do each rotation separately
        self.rotateX(xAng)
        self.rotateY(yAng)
        self.rotateZ(zAng)

    #Rotate in YZ plane about center
    def rotateX(self,ang):
        c0=self.center[0]
        c1=self.center[1]
        c2=self.center[2]
        self.translate(-c0,-c1,-c2)
        c=np.cos(ang)
        s=np.sin(ang)
        rotationMatrix=np.array([[1,0,0,0],
                                [0,c,-s,0],
                                [0,s,c,0],
                                [0,0,0,1]])
        for i in range(len(self.vertices)):
            self.vertices[i]=rotationMatrix@self.vertices[i]
        self.translate(c0,c1,c2)

    #Rotate in XZ plane about center
    def rotateY(self,ang):
        c0=self.center[0]
        c1=self.center[1]
        c2=self.center[2]
        self.translate(-c0,-c1,-c2)
        c=np.cos(ang)
        s=np.sin(ang)
        rotationMatrix=np.array([[c,0,-s,0],
                                [0,1,0,0],
                                [s,0,c,0],
                                [0,0,0,1]])
        for i in range(len(self.vertices)):
            self.vertices[i]=rotationMatrix@self.vertices[i]
        self.translate(c0,c1,c2)

    #Rotate in XY plane about center
    def rotateZ(self,ang):
        c0=self.center[0]
        c1=self.center[1]
        c2=self.center[2]
        self.translate(-c0,-c1,-c2)
        c=np.cos(ang)
        s=np.sin(ang)
        rotationMatrix=np.array([[c,-s,0,0],
                                [s,c,0,0],
                                [0,0,1,0],
                                [0,0,0,1]])
        for i in range(len(self.vertices)):
            self.vertices[i]=rotationMatrix@self.vertices[i]
        self.translate(c0,c1,c2)

    #Translates vertices and center
    def translate(self,x,y,z):
        translationMatrix=np.array([[1,0,0,x],
                                   [0,1,0,y],
                                   [0,0,1,z],
                                   [0,0,0,1]])
        for i in range(len(self.vertices)):
            self.vertices[i]=translationMatrix@self.vertices[i]
        self.center=translationMatrix@self.center

    #Scales vertices about center
    def scale(self,f):
        c0=self.center[0]
        c1=self.center[1]
        c2=self.center[2]
        self.translate(-c0,-c1,-c2)
        scaleMatrix=np.diag(np.array([f,f,f,1]))
        for i in range(len(self.vertices)):
            self.vertices[i]=scaleMatrix@self.vertices[i]
        self.center=scaleMatrix@self.center
        self.translate(c0,c1,c2)

    #Uses the computed view/projection matrix to transform vertices
    #Then draws itself on the passed pygame screen
    def drawSelf(self,screen,WIDTH,HEIGHT,drawingTransformation):
        transformed=[]
        for vertex in self.vertices:
            transformed.append(drawingTransformation@vertex)

        projected=[]
        for vertex in transformed:
            scale=vertex[3]
            if(abs(scale)<0.000001):
                projected.append([0,0]) #Uh edge case here
            else:
                vertex/=scale
                projected.append([int((vertex[0]*0.5+0.5)*WIDTH),int((vertex[1]*0.5+0.5)*HEIGHT)])

        #Draw the lines between each pair of points in each edge
        for edge in self.edges:
            p1=projected[edge[0]]
            p2=projected[edge[1]]
            pygame.draw.line(screen,(0,0,0),p1,p2,3)

# ------- CAMERA STUFF HERE ------- #

cameraPos=np.array([0.0,0.0,0.0])
cameraRotX=0
cameraRotY=0

def inverseCamera():
    c=np.cos(cameraRotX)
    s=np.sin(cameraRotX)
    rotationX=np.array([[1,0,0,0],
                       [0,c,-s,0],
                       [0,s,c,0],
                       [0,0,0,1]])
    c=np.cos(cameraRotY)
    s=np.sin(cameraRotY)
    rotationY=np.array([[c,0,-s,0],
                       [0,1,0,0],
                       [s,0,c,0],
                       [0,0,0,1]])
    rotationMatrix=rotationY@rotationX
    inverseRotation=rotationMatrix.T       #As rotation matrices are orthogonal
    inverseTranslation=np.array([[1,0,0,-cameraPos[0]],
                                [0,1,0,-cameraPos[1]],
                                [0,0,1,-cameraPos[2]],
                                [0,0,0,1]])

    #First undo camera translation, then rotate back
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

# ------- DECLARE CUBES AND INITIALIZE AS Object3D ------- #

cubeVertices=np.array([[-1,-1,-1],
                       [-1,-1,1],
                       [-1,1,-1],
                       [-1,1,1],
                       [1,-1,-1],
                       [1,-1,1],
                       [1,1,-1],
                       [1,1,1]],dtype=float)
cubeEdges=[[0,1],[0,2],[0,4],[1,3],[1,5],
    [2,3],[2,6],[3,7],[4,5],[4,6],[5,7],[6,7]]
cubeCenter=[0,0,0]
cube=Object3D(cubeVertices,cubeEdges,cubeCenter)

#Move it far away
cube.scale(1)
cube.translate(0,0,-3)


cubeVertices2=np.array([[-1,-1,-1],
                       [-1,-1,1],
                       [-1,1,-1],
                       [-1,1,1],
                       [1,-1,-1],
                       [1,-1,1],
                       [1,1,-1],
                       [1,1,1]],dtype=float)
cubeEdges2=[[0,1],[0,2],[0,4],[1,3],[1,5],
    [2,3],[2,6],[3,7],[4,5],[4,6],[5,7],[6,7]]
cubeCenter2=[0,0,0]
cube2=Object3D(cubeVertices,cubeEdges,cubeCenter)

#Make a smaller second cube
cube2.scale(0.5)
cube2.translate(0,0,-3)


# ------- PYGAME SETUP HERE ------- #

pygame.init()

screen=pygame.display.set_mode((WIDTH,HEIGHT))
pygame.display.set_caption("3D Rotation Demo")
clock=pygame.time.Clock()



# ------- CONTROL HERE ------- #

objects=[cube,cube2]

running=True

while running:
    #Exit if necessary
    for event in pygame.event.get():
        if event.type==pygame.QUIT:
            running=False

    
    dt = clock.tick(60) / 1000

    # ------- CAMERA TRANSFORMATIONS ------- #
    keys = pygame.key.get_pressed()

    forward = np.array([np.sin(cameraRotY),0,np.cos(cameraRotY)])

    right = np.array([np.cos(cameraRotX),0,-np.sin(cameraRotX)])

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

    #White screen
    screen.fill((255, 255, 255))

    #Rotate the cube
    cube.rotate(dt*0.3,dt*0.4,0)
    cube2.rotate(dt*0.7,dt*0.56,0)

    #Translate to camera coordinates
    view=inverseCamera()

    drawingTransformation=projectionMatrix@view

    # Project and draw
    for object in objects:
        object.drawSelf(screen,WIDTH,HEIGHT,drawingTransformation)

    pygame.display.flip()

pygame.quit()
sys.exit()
