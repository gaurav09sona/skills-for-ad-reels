import math
import unittest
from camera_path import camera_keys


def pose(frame, x, y):
    return dict(frame=frame, target=[0,0,0], position=[x,y,0], lens=48, daylight=.5)


class CameraTest(unittest.TestCase):
    def test_dolly(self):
        keys = [pose(0,1,0),pose(12,3,0),pose(24,9,0)]
        self.assertEqual(list(camera_keys(dict(camera=keys))),keys)
        path = list(camera_keys(dict(camera=keys,cameraPath='carry')))
        self.assertEqual(path[::12],keys)
        scales = [math.log(math.hypot(*k['position'])) for k in path]
        for a,b in zip(scales,scales[1:]):
            self.assertAlmostEqual(b-a,math.log(9)/24)

    def test_arc(self):
        keys = [pose(0,0,1),pose(7,-1,0),pose(22,0,-1),pose(29,0,-1)]
        path = list(camera_keys(dict(camera=keys,cameraPath='settle')))
        for key in path:
            self.assertAlmostEqual(math.hypot(*key['position']),1)
        self.assertGreater(path[6]['position'][1],0)
        self.assertLess(path[8]['position'][1],0)
        self.assertAlmostEqual(path[26]['position'][1],-1)


if __name__ == '__main__':
    unittest.main()
