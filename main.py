from vpython import *
import numpy as np

# 검정색 테마 설정
scene.background = color.black
scene.width = 1200
scene.height = 800
scene.title = "4D Physics & Geometry Simulator"

# UI 요소들을 위한 위치 설정
scene.caption = "\n"

# 4D 회전 행렬 함수들
def rotate_xy(angle):
    c, s = np.cos(angle), np.sin(angle)
    return np.array([
        [c, -s, 0, 0],
        [s, c, 0, 0],
        [0, 0, 1, 0],
        [0, 0, 0, 1]
    ])

def rotate_xz(angle):
    c, s = np.cos(angle), np.sin(angle)
    return np.array([
        [c, 0, -s, 0],
        [0, 1, 0, 0],
        [s, 0, c, 0],
        [0, 0, 0, 1]
    ])

def rotate_xw(angle):
    c, s = np.cos(angle), np.sin(angle)
    return np.array([
        [c, 0, 0, -s],
        [0, 1, 0, 0],
        [0, 0, 1, 0],
        [s, 0, 0, c]
    ])

def rotate_yz(angle):
    c, s = np.cos(angle), np.sin(angle)
    return np.array([
        [1, 0, 0, 0],
        [0, c, -s, 0],
        [0, s, c, 0],
        [0, 0, 0, 1]
    ])

def rotate_yw(angle):
    c, s = np.cos(angle), np.sin(angle)
    return np.array([
        [1, 0, 0, 0],
        [0, c, 0, -s],
        [0, 0, 1, 0],
        [0, s, 0, c]
    ])

def rotate_zw(angle):
    c, s = np.cos(angle), np.sin(angle)
    return np.array([
        [1, 0, 0, 0],
        [0, 1, 0, 0],
        [0, 0, c, -s],
        [0, 0, s, c]
    ])

# 4D에서 3D로 투영 (Perspective projection)
def project_4d_to_3d(point4d, distance=2):
    w = point4d[3]
    factor = distance / (distance - w)
    return np.array([point4d[0] * factor, point4d[1] * factor, point4d[2] * factor])

# 4D 물체 클래스
class Shape4D:
    def __init__(self, vertices, edges, name, colors=None):
        self.vertices = np.array(vertices)
        self.edges = edges
        self.name = name
        self.colors = colors if colors else [color.white] * len(vertices)
        self.spheres = []
        self.cylinders = []
        self.angle_xy = 0
        self.angle_xz = 0
        self.angle_xw = 0
        self.angle_yz = 0
        self.angle_yw = 0
        self.angle_zw = 0
    
    def clear_visual(self):
        for s in self.spheres:
            s.visible = False
            del s
        for c in self.cylinders:
            c.visible = False
            del c
        self.spheres = []
        self.cylinders = []
        
    def create_visual(self):
        self.clear_visual()
        self.spheres = []
        self.cylinders = []
        
        # 정점 생성
        for i, vertex in enumerate(self.vertices):
            vertex_color = self.colors[i] if i < len(self.colors) else color.white
            sphere_obj = sphere(radius=0.08, color=vertex_color, emissive=True)
            self.spheres.append(sphere_obj)
        
        # 간선 생성
        for edge in self.edges:
            cylinder_obj = cylinder(radius=0.03, color=color.gray(0.7))
            self.cylinders.append(cylinder_obj)
    
    def update(self):
        # 회전 적용
        rotated = self.vertices.copy()
        rotated = rotated @ rotate_xy(self.angle_xy).T
        rotated = rotated @ rotate_xz(self.angle_xz).T
        rotated = rotated @ rotate_xw(self.angle_xw).T
        rotated = rotated @ rotate_yz(self.angle_yz).T
        rotated = rotated @ rotate_yw(self.angle_yw).T
        rotated = rotated @ rotate_zw(self.angle_zw).T
        
        # 3D로 투영
        projected = []
        for vertex in rotated:
            proj = project_4d_to_3d(vertex)
            projected.append(proj)
        
        # 정점 위치 업데이트
        for i, sphere_obj in enumerate(self.spheres):
            sphere_obj.pos = vector(*projected[i])
        
        # 간선 위치 업데이트
        for i, (start, end) in enumerate(self.edges):
            if i < len(self.cylinders):
                start_pos = vector(*projected[start])
                end_pos = vector(*projected[end])
                self.cylinders[i].pos = start_pos
                self.cylinders[i].axis = end_pos - start_pos

# 기존 기하학적 도형들
def create_tesseract():
    vertices = []
    for x in [-1, 1]:
        for y in [-1, 1]:
            for z in [-1, 1]:
                for w in [-1, 1]:
                    vertices.append([x, y, z, w])
    
    edges = []
    for i in range(16):
        for j in range(i+1, 16):
            diff = sum(abs(vertices[i][k] - vertices[j][k]) for k in range(4))
            if diff == 2:
                edges.append((i, j))
    
    return Shape4D(vertices, edges, "Tesseract (8-cell)")

def create_pentachoron():
    vertices = [
        [1, 1, 1, -1/np.sqrt(5)],
        [1, -1, -1, -1/np.sqrt(5)],
        [-1, 1, -1, -1/np.sqrt(5)],
        [-1, -1, 1, -1/np.sqrt(5)],
        [0, 0, 0, 4/np.sqrt(5)]
    ]
    
    edges = []
    for i in range(5):
        for j in range(i+1, 5):
            edges.append((i, j))
    
    return Shape4D(vertices, edges, "5-cell (Pentachoron)")

def create_16cell():
    vertices = []
    for i in range(4):
        for sign in [-2, 2]:
            v = [0, 0, 0, 0]
            v[i] = sign
            vertices.append(v)
    
    edges = []
    for i in range(8):
        for j in range(i+1, 8):
            dot = sum(vertices[i][k] * vertices[j][k] for k in range(4))
            if dot == 0:
                edges.append((i, j))
    
    return Shape4D(vertices, edges, "16-cell")

def create_24cell():
    vertices = []
    for i in range(4):
        for sign in [-1, 1]:
            v = [0, 0, 0, 0]
            v[i] = sign * 2
            vertices.append(v)
    
    for x in [-1, 1]:
        for y in [-1, 1]:
            for z in [-1, 1]:
                for w in [-1, 1]:
                    vertices.append([x, y, z, w])
    
    edges = []
    for i in range(24):
        for j in range(i+1, 24):
            dist_sq = sum((vertices[i][k] - vertices[j][k])**2 for k in range(4))
            if abs(dist_sq - 2) < 0.1:
                edges.append((i, j))
    
    return Shape4D(vertices, edges, "24-cell")

def create_120cell():
    phi = (1 + np.sqrt(5)) / 2
    vertices = []
    
    # 기본 정점들
    for x in [-1, 1]:
        for y in [-1, 1]:
            for z in [-1, 1]:
                for w in [-1, 1]:
                    vertices.append([x, y, z, w])
    
    # 황금비 좌표
    coords = [0, 1/phi, phi]
    for perm in [(0,1,2), (1,0,2), (2,0,1), (0,2,1), (1,2,0), (2,1,0)]:
        for signs in [(-1,-1), (-1,1), (1,-1), (1,1)]:
            v = [0, 0, 0, 0]
            v[perm[0]] = coords[0]
            v[perm[1]] = coords[1] * signs[0]
            v[perm[2]] = coords[2] * signs[1]
            if len(vertices) < 40:  # 제한
                vertices.append(v[:])
    
    edges = []
    for i in range(len(vertices)):
        for j in range(i+1, len(vertices)):
            dist_sq = sum((vertices[i][k] - vertices[j][k])**2 for k in range(4))
            if abs(dist_sq - 4) < 1:
                edges.append((i, j))
    
    return Shape4D(vertices, edges, "120-cell (partial)")

def create_600cell():
    phi = (1 + np.sqrt(5)) / 2
    vertices = []
    
    for signs in [(1,1,1,1), (-1,1,1,1), (1,-1,1,1), (1,1,-1,1), 
                  (1,1,1,-1), (-1,-1,1,1), (-1,1,-1,1), (-1,1,1,-1),
                  (1,-1,-1,1), (1,-1,1,-1), (1,1,-1,-1), (-1,-1,-1,1),
                  (-1,-1,1,-1), (-1,1,-1,-1), (1,-1,-1,-1), (-1,-1,-1,-1)]:
        vertices.append([s*0.5 for s in signs])
    
    for i in range(4):
        for sign in [-1, 1]:
            v = [0, 0, 0, 0]
            v[i] = sign * phi * 0.5
            vertices.append(v)
    
    edges = []
    for i in range(len(vertices)):
        for j in range(i+1, len(vertices)):
            dist_sq = sum((vertices[i][k] - vertices[j][k])**2 for k in range(4))
            if abs(dist_sq - 1) < 0.3:
                edges.append((i, j))
    
    return Shape4D(vertices, edges, "600-cell")

def create_duocylinder():
    vertices = []
    n = 12
    for i in range(n):
        for j in range(n):
            theta1 = 2 * np.pi * i / n
            theta2 = 2 * np.pi * j / n
            vertices.append([
                np.cos(theta1) * 1.5,
                np.sin(theta1) * 1.5,
                np.cos(theta2) * 1.5,
                np.sin(theta2) * 1.5
            ])
    
    edges = []
    for i in range(n):
        for j in range(n):
            idx = i * n + j
            next_i = ((i + 1) % n) * n + j
            edges.append((idx, next_i))
            next_j = i * n + ((j + 1) % n)
            edges.append((idx, next_j))
    
    return Shape4D(vertices, edges, "Duocylinder")

def create_clifford_torus():
    vertices = []
    n = 16
    for i in range(n):
        for j in range(n):
            theta1 = 2 * np.pi * i / n
            theta2 = 2 * np.pi * j / n
            r = 1.2
            vertices.append([
                r * np.cos(theta1) / np.sqrt(2),
                r * np.sin(theta1) / np.sqrt(2),
                r * np.cos(theta2) / np.sqrt(2),
                r * np.sin(theta2) / np.sqrt(2)
            ])
    
    edges = []
    for i in range(n):
        for j in range(n):
            idx = i * n + j
            next_i = ((i + 1) % n) * n + j
            next_j = i * n + ((j + 1) % n)
            edges.append((idx, next_i))
            edges.append((idx, next_j))
    
    return Shape4D(vertices, edges, "Clifford Torus")

def create_hypersphere():
    vertices = []
    n_points = 30
    
    for i in range(n_points):
        theta1 = np.random.uniform(0, 2*np.pi)
        theta2 = np.random.uniform(0, np.pi)
        theta3 = np.random.uniform(0, np.pi)
        
        x = np.cos(theta1)
        y = np.sin(theta1) * np.cos(theta2)
        z = np.sin(theta1) * np.sin(theta2) * np.cos(theta3)
        w = np.sin(theta1) * np.sin(theta2) * np.sin(theta3)
        
        vertices.append([x*1.5, y*1.5, z*1.5, w*1.5])
    
    edges = []
    for i in range(n_points):
        distances = []
        for j in range(n_points):
            if i != j:
                dist = sum((vertices[i][k] - vertices[j][k])**2 for k in range(4))
                distances.append((dist, j))
        distances.sort()
        for _, j in distances[:4]:
            if (i, j) not in edges and (j, i) not in edges:
                edges.append((i, j))
    
    return Shape4D(vertices, edges, "Hypersphere")

def create_klein_bottle():
    vertices = []
    n = 12
    for u_idx in range(n):
        for v_idx in range(n):
            u = 2 * np.pi * u_idx / n
            v = 2 * np.pi * v_idx / n
            
            r = 2
            x = (r + np.cos(u/2) * np.sin(v) - np.sin(u/2) * np.sin(2*v)) * np.cos(u)
            y = (r + np.cos(u/2) * np.sin(v) - np.sin(u/2) * np.sin(2*v)) * np.sin(u)
            z = np.sin(u/2) * np.sin(v) + np.cos(u/2) * np.sin(2*v)
            w = np.cos(v)
            
            scale = 0.8
            vertices.append([x*scale, y*scale, z*scale, w*scale])
    
    edges = []
    for i in range(n):
        for j in range(n):
            idx = i * n + j
            next_u = ((i + 1) % n) * n + j
            next_v = i * n + ((j + 1) % n)
            edges.append((idx, next_u))
            edges.append((idx, next_v))
    
    return Shape4D(vertices, edges, "Klein Bottle")

# 물리적 현상 시뮬레이션 (선택된 5개)

def create_minkowski_spacetime():
    """민코프스키 시공간"""
    vertices = []
    colors = []
    
    # 시공간 격자점들
    for t in [-2, -1, 0, 1, 2]:
        for x in [-1.5, 0, 1.5]:
            for y in [-1.5, 0, 1.5]:
                for z in [0]:  # z=0 평면으로 단순화
                    vertices.append([x, y, z, t])  # (x,y,z,t)
                    # 시간에 따른 색상 변화
                    if t < 0:
                        colors.append(color.red)
                    elif t == 0:
                        colors.append(color.white)
                    else:
                        colors.append(color.blue)
    
    edges = []
    n_time = 5
    n_space = 3
    
    # 시공간 연결
    for t_idx in range(n_time):
        for x_idx in range(n_space):
            for y_idx in range(n_space):
                idx = t_idx * n_space * n_space + x_idx * n_space + y_idx
                
                # 시간 방향 연결
                if t_idx < n_time - 1:
                    next_t_idx = idx + n_space * n_space
                    edges.append((idx, next_t_idx))
                
                # 공간 방향 연결
                if x_idx < n_space - 1:
                    next_x_idx = idx + n_space
                    edges.append((idx, next_x_idx))
                if y_idx < n_space - 1:
                    next_y_idx = idx + 1
                    edges.append((idx, next_y_idx))
    
    return Shape4D(vertices, edges, "Minkowski Spacetime", colors)

def create_light_cone():
    """라이트콘 구조"""
    vertices = []
    colors = []
    
    # 라이트콘의 꼭짓점 (원점)
    vertices.append([0, 0, 0, 0])
    colors.append(color.white)
    
    # 과거와 미래 라이트콘
    n = 16
    for t_sign in [-1, 1]:  # 과거/미래
        for angle in np.linspace(0, 2*np.pi, n):
            for r in [0.5, 1.0, 1.5]:  # 다른 시간 층
                t = t_sign * r
                x = r * np.cos(angle)
                y = r * np.sin(angle)
                z = 0
                vertices.append([x, y, z, t])
                
                if t_sign < 0:
                    colors.append(color.orange)  # 과거
                else:
                    colors.append(color.cyan)    # 미래
    
    # 공간적 분리 영역의 점들
    for angle in np.linspace(0, 2*np.pi, n//2):
        x = 2 * np.cos(angle)
        y = 2 * np.sin(angle)
        z = 0
        t = 0.5  # |t| < |r|
        vertices.append([x, y, z, t])
        colors.append(color.green)  # 공간적 분리
    
    edges = []
    # 원점에서 라이트콘 표면으로
    for i in range(1, len(vertices)):
        if i <= n*6:  # 라이트콘 점들만
            edges.append((0, i))
    
    # 각 시간층 내부 연결
    for t_idx in range(2):  # 과거/미래
        for r_idx in range(3):  # 반지름
            start_idx = 1 + t_idx * n * 3 + r_idx * n
            for i in range(n):
                next_i = start_idx + (i + 1) % n
                edges.append((start_idx + i, next_i))
    
    return Shape4D(vertices, edges, "Light Cone", colors)

def create_worldline():
    """입자의 월드라인"""
    vertices = []
    colors = []
    
    n_points = 20
    # 곡선 월드라인 (가속하는 입자)
    for i in range(n_points):
        t = i / (n_points - 1) * 4 - 2  # 시간: -2 to 2
        
        # 가속 운동
        x = 0.5 * t**2  # 포물선 궤도
        y = np.sin(t) * 0.5  # 진동
        z = 0
        
        vertices.append([x, y, z, t])
        
        # 속도에 따른 색상 (적색편이/청색편이)
        velocity = abs(t)  # 단순화된 속도
        if velocity > 1:
            colors.append(color.red)     # 고속
        elif velocity > 0.5:
            colors.append(color.yellow)  # 중속
        else:
            colors.append(color.white)   # 저속
    
    edges = []
    # 월드라인 연결
    for i in range(n_points - 1):
        edges.append((i, i + 1))
    
    # 동시성 면들 (공간적 슬라이스)
    for t_idx in [5, 10, 15]:
        base_x = vertices[t_idx][0]
        base_t = vertices[t_idx][3]
        
        # 동시성 면의 점들
        for dx in [-1, 1]:
            x = base_x + dx
            y = 0
            z = 0
            t = base_t
            
            vertices.append([x, y, z, t])
            colors.append(color.gray(0.5))
            edges.append((t_idx, len(vertices) - 1))
    
    return Shape4D(vertices, edges, "Particle Worldline", colors)

def create_em_field():
    """전자기장 텐서"""
    vertices = []
    colors = []
    
    # 4차원 전자기장 표현
    n = 8
    for i in range(n):
        for j in range(n):
            # 전기장과 자기장의 4차원 표현
            theta = 2 * np.pi * i / n
            phi = np.pi * j / (n-1)
            
            # 전기장 성분 (시간-공간)
            E_x = np.cos(theta) * np.sin(phi)
            E_y = np.sin(theta) * np.sin(phi)
            E_z = np.cos(phi)
            
            # 자기장 성분 (공간-공간)
            B_magnitude = np.sin(theta + phi)
            
            x = E_x * 1.5
            y = E_y * 1.5
            z = E_z * 1.5
            w = B_magnitude * 1.5
            
            vertices.append([x, y, z, w])
            
            # 필드 강도에 따른 색상
            field_strength = np.sqrt(E_x**2 + E_y**2 + E_z**2 + B_magnitude**2)
            if field_strength > 1.5:
                colors.append(color.red)
            elif field_strength > 1.0:
                colors.append(color.yellow)
            else:
                colors.append(color.blue)
    
    edges = []
    # 필드 라인 연결
    for i in range(n):
        for j in range(n):
            idx = i * n + j
            
            # 인접한 점들 연결
            if i < n - 1:
                edges.append((idx, idx + n))
            if j < n - 1:
                edges.append((idx, idx + 1))
            
            # 대각선 연결 (일부)
            if i < n - 1 and j < n - 1 and (i + j) % 3 == 0:
                edges.append((idx, idx + n + 1))
    
    return Shape4D(vertices, edges, "EM Field Tensor", colors)

def create_quantum_tunneling():
    """양자 터널링"""
    vertices = []
    colors = []
    
    # 에너지 장벽과 파동함수
    n_x = 15
    n_t = 10
    
    for x_idx in range(n_x):
        for t_idx in range(n_t):
            x = (x_idx - n_x//2) * 0.3  # 위치
            t = t_idx * 0.2             # 시간
            
            # 에너지 장벽 (가우시안)
            barrier_center = 0
            barrier_width = 0.5
            V = 2 * np.exp(-(x - barrier_center)**2 / barrier_width**2)
            
            # 파동함수 (터널링)
            if x < -1:
                # 입사파
                psi = np.cos(2*np.pi*x - 3*t) * np.exp(-0.1*t)
            elif x > 1:
                # 투과파
                psi = 0.3 * np.cos(2*np.pi*x - 3*t) * np.exp(-0.2*t)
            else:
                # 장벽 내부
                psi = 0.1 * np.exp(-x**2) * np.cos(3*t)
            
            y = psi  # 파동함수 실수부
            z = V    # 퍼텐셜
            w = t    # 시간
            
            vertices.append([x, y, z, w])
            
            # 확률 밀도에 따른 색상
            prob_density = psi**2
            if prob_density > 0.5:
                colors.append(color.red)
            elif prob_density > 0.1:
                colors.append(color.yellow)
            else:
                colors.append(color.blue)
    
    edges = []
    # 시공간 격자 연결
    for x_idx in range(n_x):
        for t_idx in range(n_t):
            idx = x_idx * n_t + t_idx
            
            # 공간 방향
            if x_idx < n_x - 1:
                edges.append((idx, idx + n_t))
            
            # 시간 방향
            if t_idx < n_t - 1:
                edges.append((idx, idx + 1))
    
    return Shape4D(vertices, edges, "Quantum Tunneling", colors)

# 추가 기하학적 도형들

def create_hyperpyramid():
    vertices = [
        [0, 0, 0, -1.5],
        [1.5, 0, 0, -1],
        [-0.75, 1.3, 0, -1],
        [-0.75, -1.3, 0, -1],
        [0, 0, 1.5, -1],
        [0, 0, 0, 2]
    ]
    
    edges = [
        (0, 1), (0, 2), (0, 3), (0, 4),
        (1, 2), (2, 3), (3, 1),
        (1, 4), (2, 4), (3, 4),
        (5, 0), (5, 1), (5, 2), (5, 3), (5, 4)
    ]
    
    return Shape4D(vertices, edges, "Hyperpyramid")

def create_hypercross():
    vertices = []
    vertices.append([0, 0, 0, 0])
    
    for i in range(4):
        for dist in [0.7, 1.4]:
            for sign in [-1, 1]:
                v = [0, 0, 0, 0]
                v[i] = sign * dist
                vertices.append(v)
    
    edges = []
    for i in range(1, len(vertices)):
        for j in range(i+1, len(vertices)):
            same_axis = False
            for k in range(4):
                if vertices[i][k] != 0 and vertices[j][k] != 0:
                    other_zero = True
                    for m in range(4):
                        if m != k and (vertices[i][m] != 0 or vertices[j][m] != 0):
                            other_zero = False
                    if other_zero:
                        same_axis = True
                        break
            
            if same_axis:
                edges.append((i, j))
        
        if sum(abs(vertices[i][k]) for k in range(4)) < 1:
            edges.append((0, i))
    
    return Shape4D(vertices, edges, "Hypercross")

def create_hyperprism():
    vertices = []
    for w in [-1, 1]:
        for angle in [0, 2*np.pi/3, 4*np.pi/3]:
            x = np.cos(angle) * 1.2
            y = np.sin(angle) * 1.2
            vertices.append([x, y, -1, w])
            vertices.append([x, y, 1, w])
    
    edges = []
    for w_offset in [0, 6]:
        for i in range(3):
            edges.append((w_offset + i*2, w_offset + ((i+1)%3)*2))
            edges.append((w_offset + i*2 + 1, w_offset + ((i+1)%3)*2 + 1))
        for i in range(3):
            edges.append((w_offset + i*2, w_offset + i*2 + 1))
    
    for i in range(6):
        edges.append((i, i + 6))
    
    return Shape4D(vertices, edges, "Hyperprism")

def create_hypercube_net():
    """테서랙트의 전개도"""
    vertices = []
    # 8개의 정육면체가 연결된 형태
    cube_centers = [
        [0, 0, 0, 0],    # 중앙
        [2, 0, 0, 0],    # +x
        [-2, 0, 0, 0],   # -x  
        [0, 2, 0, 0],    # +y
        [0, -2, 0, 0],   # -y
        [0, 0, 2, 0],    # +z
        [0, 0, -2, 0],   # -z
        [0, 0, 0, 2]     # +w
    ]
    
    for center in cube_centers:
        for dx in [-0.5, 0.5]:
            for dy in [-0.5, 0.5]:
                for dz in [-0.5, 0.5]:
                    vertices.append([
                        center[0] + dx,
                        center[1] + dy, 
                        center[2] + dz,
                        center[3]
                    ])
    
    edges = []
    # 각 정육면체 내부 연결
    for cube_idx in range(8):
        base = cube_idx * 8
        cube_edges = [
            (0,1), (2,3), (4,5), (6,7),  # x 방향
            (0,2), (1,3), (4,6), (5,7),  # y 방향  
            (0,4), (1,5), (2,6), (3,7)   # z 방향
        ]
        for e1, e2 in cube_edges:
            edges.append((base + e1, base + e2))
    
    # 정육면체들 간 연결
    center_cube = 0
    for other_cube in range(1, 8):
        edges.append((center_cube * 8, other_cube * 8))
    
    return Shape4D(vertices, edges, "Hypercube Net")

def create_stella_octangula_4d():
    """4차원 스텔라 옥탄굴라"""
    vertices = []
    
    # 두 개의 16-cell이 교차하는 형태
    # 첫 번째 16-cell
    for i in range(4):
        for sign in [-1.5, 1.5]:
            v = [0, 0, 0, 0]
            v[i] = sign
            vertices.append(v)
    
    # 두 번째 16-cell (45도 회전)
    coords = [1.06, 1.06, 0, 0]  # sqrt(2)/sqrt(2) 정규화
    for i in range(4):
        for j in range(i+1, 4):
            for sx in [-1, 1]:
                for sy in [-1, 1]:
                    v = [0, 0, 0, 0]
                    v[i] = sx * coords[0]
                    v[j] = sy * coords[1] 
                    vertices.append(v)
    
    edges = []
    # 복잡한 연결 패턴
    for i in range(len(vertices)):
        for j in range(i+1, len(vertices)):
            dist_sq = sum((vertices[i][k] - vertices[j][k])**2 for k in range(4))
            if 2.8 < dist_sq < 3.5:  # 특정 거리의 점들만 연결
                edges.append((i, j))
    
    return Shape4D(vertices, edges, "Stella Octangula 4D")

def create_hyperhelix():
    """4차원 나선"""
    vertices = []
    n = 40
    
    for i in range(n):
        t = 4 * np.pi * i / n
        
        x = np.cos(t) * 1.5
        y = np.sin(t) * 1.5  
        z = np.cos(2*t) * 0.8
        w = t * 0.3 - 2
        
        vertices.append([x, y, z, w])
    
    edges = []
    for i in range(n-1):
        edges.append((i, i+1))
    
    # 추가 연결로 나선 구조 강화
    for i in range(n-3):
        if i % 3 == 0:
            edges.append((i, i+3))
    
    return Shape4D(vertices, edges, "Hyperhelix")

# 모든 도형들을 리스트로 정리
shapes = [
    # 기본 기하학적 도형들
    create_tesseract(),
    create_pentachoron(),
    create_16cell(), 
    create_24cell(),
    create_120cell(),
    create_600cell(),
    create_duocylinder(),
    create_clifford_torus(),
    create_hypersphere(),
    create_klein_bottle(),
    create_hyperpyramid(),
    create_hypercross(),
    create_hyperprism(),
    create_hypercube_net(),
    create_stella_octangula_4d(),
    create_hyperhelix(),
    
    # 물리적 현상들
    create_minkowski_spacetime(),
    create_light_cone(),
    create_worldline(),
    create_em_field(),
    create_quantum_tunneling()
]

current_shape_index = 0
current_shape = shapes[current_shape_index]
current_shape.create_visual()

# UI 컨트롤
def change_shape(menu):
    global current_shape_index, current_shape
    current_shape.clear_visual()
    current_shape_index = menu.index
    current_shape = shapes[current_shape_index]
    current_shape.angle_xy = 0
    current_shape.angle_xz = 0
    current_shape.angle_xw = 0
    current_shape.angle_yz = 0
    current_shape.angle_yw = 0
    current_shape.angle_zw = 0
    current_shape.create_visual()
    shape_label.text = f"<b>Current Shape: {current_shape.name}</b>"
    show_category_info()      # 추가: 카테고리 갱신
    update_description()      # 추가: 설명 갱신

# 메뉴 생성
shape_menu = menu(choices=[s.name for s in shapes], index=0, bind=change_shape)
scene.append_to_caption(' Select 4D Shape/Physics\n\n')

shape_label = wtext(text=f"<b>Current Shape: {current_shape.name}</b>")
scene.append_to_caption('\n\n')

# 카테고리 정보 표시
def show_category_info():
    category = ""
    if current_shape_index < 16:
        category = "Geometric Shape"
    else:
        category = "Physical Phenomenon"
    
    category_label.text = f"<b>Category: {category}</b>"

category_label = wtext(text="<b>Category: Geometric Shape</b>")
scene.append_to_caption('\n\n')

# 회전 컨트롤
scene.append_to_caption('<b>4D Rotation Controls:</b>\n')

scene.append_to_caption('XY Rotation: ')
slider_xy = slider(min=-0.1, max=0.1, value=0.01, length=300, bind=lambda s: None)
scene.append_to_caption('\n')

scene.append_to_caption('XZ Rotation: ')
slider_xz = slider(min=-0.1, max=0.1, value=0.005, length=300, bind=lambda s: None)
scene.append_to_caption('\n')

scene.append_to_caption('XW Rotation: ')
slider_xw = slider(min=-0.1, max=0.1, value=0.01, length=300, bind=lambda s: None)
scene.append_to_caption('\n')

scene.append_to_caption('YZ Rotation: ')
slider_yz = slider(min=-0.1, max=0.1, value=0, length=300, bind=lambda s: None)
scene.append_to_caption('\n')

scene.append_to_caption('YW Rotation: ')
slider_yw = slider(min=-0.1, max=0.1, value=0, length=300, bind=lambda s: None)
scene.append_to_caption('\n')

scene.append_to_caption('ZW Rotation: ')
slider_zw = slider(min=-0.1, max=0.1, value=0.005, length=300, bind=lambda s: None)
scene.append_to_caption('\n\n')

# 리셋 버튼
def reset_rotation():
    slider_xy.value = 0
    slider_xz.value = 0
    slider_xw.value = 0
    slider_yz.value = 0
    slider_yw.value = 0
    slider_zw.value = 0
    current_shape.angle_xy = 0
    current_shape.angle_xz = 0
    current_shape.angle_xw = 0
    current_shape.angle_yz = 0
    current_shape.angle_yw = 0
    current_shape.angle_zw = 0

button(text="Reset Rotation", bind=reset_rotation)
scene.append_to_caption('\n\n')

# 물리학 프리셋 회전 패턴
def apply_physics_preset():
    """물리 현상에 특화된 회전"""
    if current_shape_index >= 16:  # 물리 현상들
        slider_xw.value = 0.02  # 시간축 강조
        slider_yz.value = 0.01
        slider_xy.value = 0.005
    else:
        slider_xy.value = 0.02
        slider_xw.value = 0.01
        slider_zw.value = 0.015

def apply_geometric_preset():
    """기하학적 도형에 특화된 회전"""
    slider_xz.value = 0.015
    slider_yw.value = 0.02
    slider_xy.value = 0.01

def apply_complex_preset():
    """복잡한 회전 패턴"""
    slider_xy.value = 0.008
    slider_xz.value = 0.012
    slider_xw.value = 0.015
    slider_yz.value = 0.006
    slider_yw.value = 0.009
    slider_zw.value = 0.011

scene.append_to_caption('<b>Rotation Presets:</b>\n')
button(text="Physics", bind=apply_physics_preset)
scene.append_to_caption(' ')
button(text="Geometric", bind=apply_geometric_preset) 
scene.append_to_caption(' ')
button(text="Complex", bind=apply_complex_preset)
scene.append_to_caption('\n\n')

# 설명 텍스트
scene.append_to_caption('<b>Description:</b>\n')
desc_text = wtext(text="4D geometric shapes and physical phenomena visualization.")
scene.append_to_caption('\n\n')

def update_description():
    descriptions = {
        0: "Tesseract: 4D hypercube with 16 vertices, 32 edges, 24 faces, 8 cells",
        1: "5-cell: Simplest 4D polytope, 4D analog of tetrahedron",
        2: "16-cell: 4D cross-polytope, dual of tesseract",
        3: "24-cell: Self-dual 4D polytope with octahedral cells",
        4: "120-cell: Most complex regular 4D polytope (partial representation)",
        5: "600-cell: 4D polytope with tetrahedral cells",
        6: "Duocylinder: Cartesian product of two circles",
        7: "Clifford Torus: Flat torus embedded in 4D space",
        8: "Hypersphere: 4D sphere surface",
        9: "Klein Bottle: Non-orientable 4D surface",
        10: "Hyperpyramid: 4D pyramid with 3D base",
        11: "Hypercross: 4D cross shape along coordinate axes",
        12: "Hyperprism: 4D extension of triangular prism",
        13: "Hypercube Net: Unfolded tesseract structure",
        14: "Stella Octangula 4D: Compound of two 16-cells",
        15: "Hyperhelix: 4D spiral structure",
        16: "Minkowski Spacetime: 4D spacetime with time-space grid",
        17: "Light Cone: Causal structure in relativity",
        18: "Particle Worldline: Trajectory of accelerating particle",
        19: "EM Field Tensor: 4D electromagnetic field representation",
        20: "Quantum Tunneling: Wave function through energy barrier"
    }
    
    desc_text.text = descriptions.get(current_shape_index, "Unknown shape")

# 초기 표시 보정
show_category_info()
update_description()

# 애니메이션 루프
while True:
    rate(60)
    
    current_shape.angle_xy += slider_xy.value
    current_shape.angle_xz += slider_xz.value
    current_shape.angle_xw += slider_xw.value
    current_shape.angle_yz += slider_yz.value
    current_shape.angle_yw += slider_yw.value
    current_shape.angle_zw += slider_zw.value
    
    current_shape.update()
