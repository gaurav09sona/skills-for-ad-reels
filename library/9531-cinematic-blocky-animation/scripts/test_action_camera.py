"""Run with python -B scripts/test_action_camera.py."""
import unittest
from math import radians, sin, cos, tan, pi
from action_camera import bake, dot, sub, flight
from camera_language_gate import validate_shot


def shot():
    rows=[]
    for f in range(61):
        u=f/60
        ball=[-2+4*u,.5*sin(pi*u),1+6*u*(1-u)]
        actor=[-2,0,1]
        receiver=[2,0,1]
        keep=[(ball,.15)]
        if f<=15:
            keep.append((actor,.9))
        if f>=42:
            keep.append((receiver,.9))
        rows.append(dict(frame=f+70,focus=ball,keep=keep,yaw=-30+60*u,
                         pitch=16-20*u,lead=min(1,(60-f)/8),distance=1.2))
    return rows


class TestAction(unittest.TestCase):
    def test_moving_receiver(self):
        end=[1+.4*(24/30),0,1.6]
        path=flight([0,0,1],end,24)
        self.assertEqual(path[0],[0,0,1])
        self.assertEqual(path[-1],end)
        self.assertGreater(path[12][2],end[2])
        self.assertAlmostEqual(path[12][0],end[0]/2)
        self.assertAlmostEqual(path[11][2]-2*path[12][2]+path[13][2],-9.81/900)
        with self.assertRaises(ValueError):
            flight([0,0,1],end,0)

    def test_safe_frame(self):
        rows=shot()
        for aspect in [9/16,3/4,16/9]:
            result=bake(rows,aspect=aspect)
            self.assertEqual(result,bake(rows,aspect=aspect))
            for row,cam in zip(rows,result):
                self.assertEqual(cam["frame"],row["frame"])
                a,b=map(radians,(row["yaw"],row["pitch"]))
                right=(cos(a),-sin(a),0)
                up=(sin(a)*sin(b),cos(a)*sin(b),cos(b))
                forward=(sin(a)*cos(b),cos(a)*cos(b),-sin(b))
                for center,radius in row["keep"]:
                    delta=sub(center,cam["position"])
                    for k in range(36):
                        t=k*pi/18
                        for axis,scale in [(right,aspect),(up,1)]:
                            edge=dot(delta,axis)+radius*cos(t)
                            z=dot(delta,forward)+radius*sin(t)
                            self.assertGreater(z,0)
                            self.assertLessEqual(abs(edge/z),.86*scale*tan(radians(24))+1e-8)
    def test_lead_and_rest(self):
        rows=shot()
        self.assertGreater(bake(rows)[22]["look_at"][0],rows[22]["focus"][0])
        for row in rows:
            row.update(focus=[0,0,1],keep=[([0,0,1],.5)],yaw=0,pitch=0)
        self.assertEqual(len({tuple(f["position"]) for f in bake(rows)}),1)
    def test_bad_input(self):
        for changes in [dict(frame=999),dict(keep=[]),dict(focus=[0,0,float("nan")]),dict(pitch=90)]:
            rows=shot()
            rows[1].update(changes)
            with self.assertRaises(ValueError):
                bake(rows)
    def test_camera_manifest(self):
        camera=dict(mode="action-track",anchor_target="flightArc",handoff="settle on catch")
        self.assertFalse(validate_shot(0,{"camera":camera})[0])
        for changes in [{"anchor_target":"heroWrist"},{"handoff":""},{"anchor_target":""}]:
            self.assertTrue(validate_shot(0,{"camera":camera|changes})[0])


if __name__=="__main__":
    unittest.main()
