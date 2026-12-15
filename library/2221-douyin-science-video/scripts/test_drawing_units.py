"""Whole visual-unit closure, original pixels and legacy interoperability."""
import copy,json,unittest
import numpy as np
from PIL import Image
import render_draw_on as draw
from ordered_source import compile_source_plan,check_unit_closures
from test_source_color import SourceTests

class DrawingUnitTests(unittest.TestCase):
 def setUp(self):
  self.f=SourceTests('test_rgb_shading_alpha_background_and_progress');self.f.setUp();self.root=self.f.root
  original=copy.deepcopy(self.f.data);a=np.array(Image.open(self.root/'rgba.png'));fg=a[:,:,3]>0;Y,X=np.indices(fg.shape)
  self.masks={'whole':fg,'left':fg&(X<111),'left-top':fg&(X<111)&(Y<49),'left-bottom':fg&(X<111)&(Y>=49),'right':fg&(X>=111)}
  def node(uid,children=None):
   Image.fromarray(self.masks[uid].astype(np.uint8)*255).save(self.root/f'{uid}.png')
   n=dict(id=uid,name=uid,maskFile=f'{uid}.png')
   if children:n['children']=children
   return n
  self.data=dict(schemaVersion=2,kind='ordered-source',objectId='A',drawingUnits=[node('whole',[node('left',[node('left-top'),node('left-bottom')]),node('right')])],strokes=[])
  for uid in ('left-top','left-bottom','right'):
   for s in original['strokes']:
    points=[q for q in s['points'] if self.masks[uid][q[1],q[0]]]
    if not points:continue
    coverage=[[x,y,k] for k,(x,y) in enumerate(points)]
    if len(points)==1:points=points*2
    self.data['strokes'].append(dict(strokeIndex=len(self.data['strokes']),unitId=uid,paintRole=s['paintRole'],points=points,lockedStart=points[0],lockedEnd=points[-1],coverage=coverage,coverageRadiusPx=1,directionRule='authored contour, then local tone'))
  self.save()
 def tearDown(self):self.f.tearDown()
 def save(self):self.f.data=self.data;self.f.save()
 def compile(self):
  ink=np.array(Image.open(self.root/'ink.png'))>0;tone=np.array(Image.open(self.root/'tone.png'))>0
  return compile_source_plan(self.root/'strokes.json',self.f.region,ink,tone,ink|tone)
 def test_tree_closure_and_real_render_preserve_all_rgb(self):
  samples,arc,pixels,units=self.compile();self.assertEqual([u['unitId'] for u in units],['left-top','left-bottom','left','right','whole'])
  for _,(image,tip) in enumerate(draw.render_frames(self.f.expected,self.f.panel,self.root)):final=image
  np.testing.assert_array_equal(final,self.f.expected)
  self.assertTrue(any(not p[2] for p in samples))
 def test_late_left_gap_rejected_even_if_final_coverage_complete(self):
  s=self.data['strokes'][0];pixel=s['coverage'].pop();late=copy.deepcopy(s);late['coverage']=[pixel];self.data['strokes'].append(late)
  for i,s in enumerate(self.data['strokes']):s['strokeIndex']=i
  self.save()
  with self.assertRaisesRegex(ValueError,'incomplete before leaving'):self.compile()
 def test_new_child_identifier_cannot_reopen_parent(self):
  # Rename/reorder a right child into the left subtree without changing its
  # authored parent mask. Final whole foreground is unchanged, but closure fails.
  root=self.data['drawingUnits'][0];right=root['children'].pop();root['children'][0]['children'].append(right);self.save()
  with self.assertRaisesRegex(ValueError,'parent/child'):self.compile()
 def test_late_child_reorder_rejected_without_missing_pixels(self):
  ss=self.data['strokes'];left=[s for s in ss if s['unitId']=='left-top'];other=[s for s in ss if s['unitId']!='left-top'];self.data['strokes']=other+left
  for i,s in enumerate(self.data['strokes']):s['strokeIndex']=i
  self.save()
  with self.assertRaisesRegex(ValueError,'order differs'):self.compile()
 def test_unassigned_pixels_are_not_implicitly_appended(self):
  self.data['drawingUnits']=self.data['drawingUnits'][0]['children'][:1];self.save()
  with self.assertRaisesRegex(ValueError,'unassigned pixels'):self.compile()
 def test_sibling_duplicate_ownership_rejected(self):
  root=self.data['drawingUnits'][0];root['children'].append(dict(id='duplicate',name='duplicate',maskFile='right.png'));self.save()
  with self.assertRaisesRegex(ValueError,'duplicate sibling'):self.compile()
 def test_child_gap_rejected(self):
  a=self.masks['left-top'].copy();a[40,100]=False;Image.fromarray(a.astype(np.uint8)*255).save(self.root/'left-top.png')
  with self.assertRaisesRegex(ValueError,'parent/child'):self.compile()
 def test_actual_rendered_missing_pixel_rejected_at_closure(self):
  _,_,_,units=self.compile();shown=self.masks['whole'].copy();shown[40,100]=False
  with self.assertRaisesRegex(ValueError,'actual drawing unit incomplete'):check_unit_closures(units,0,shown,1e20)
  shown[40,100]=True;self.assertEqual(check_unit_closures(units,0,shown,1e20),len(units))
 def test_normal_curved_reverse_coordinates_and_paper_gaps_allowed(self):
  self.assertTrue(any(s['points'][0][0]>s['points'][-1][0] or s['points'][0][1]>s['points'][-1][1] for s in self.data['strokes']))
  _,_,pixels,_=self.compile();self.assertFalse(any(x==99 for _,x,y in pixels))
 def test_declared_subject_first_unit_order_allowed(self):
  root=self.data['drawingUnits'][0];root['children']=root['children'][::-1]
  self.data['strokes']=sorted(self.data['strokes'],key=lambda s:0 if s['unitId']=='right' else 1)
  for i,s in enumerate(self.data['strokes']):s['strokeIndex']=i
  self.save();self.compile()
 def test_tone_only_leaf_requires_no_fake_ink(self):
  fg=self.masks['whole'];Y,X=np.indices(fg.shape);tone=self.masks['whole']&(X>100)&(X<121)&(Y>40)&(Y<57)
  # Restrict fixture to actual source tone pixels; the original ink mask stays
  # authoritative, so no real ink can be relabelled into this pure-tone leaf.
  self.data['drawingUnits']=[dict(id='tone',name='tone-only',maskFile='tone-unit.png')]
  Image.fromarray(tone.astype(np.uint8)*255).save(self.root/'tone-unit.png')
  ss=[]
  for s in self.data['strokes']:
   if s['paintRole']=='tone':s=copy.deepcopy(s);s['unitId']='tone';s['strokeIndex']=len(ss);ss.append(s)
  self.data['strokes']=ss;self.save()
  compile_source_plan(self.root/'strokes.json',self.f.region,np.zeros_like(tone),tone,tone)

class AuthoredGuideTests(unittest.TestCase):
 def test_explicit_right_first_guide_is_not_replaced_by_top_left_geometry(self):
  from prepare_source_order import guided_strokes
  points=[(np.array([[10,10],[20,10]]),[[10,10,0],[20,10,1]]),(np.array([[90,10],[100,10]]),[[90,10,0],[100,10,1]])]
  guides=[dict(id='right',name='right subject',direction='as-authored',points=[[100,10],[90,10]]),dict(id='left',name='left support',direction='as-authored',points=[[20,10],[10,10]])]
  out=guided_strokes(points,guides)
  self.assertEqual(out[0][0].tolist(),[[100,10],[90,10]])
  self.assertEqual(out[1][0].tolist(),[[20,10],[10,10]])
  for p,c in out:
   for x,y,k in c:self.assertEqual((x,y),tuple(p[k]))
 def test_missing_authored_guides_does_not_fall_back_to_skeleton_sort(self):
  from prepare_source_order import sampled_guides
  with self.assertRaisesRegex(ValueError,'authored'):sampled_guides([])

if __name__=='__main__':unittest.main()
