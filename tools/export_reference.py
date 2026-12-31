"""Generate portable machine-readable reference data inside a Markdown document."""
from pathlib import Path
import sys,json,tempfile
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
import wire_gp as w
from wgpcore.geometry import LAYOUTS
from wgpcore.scenery import PALETTES
from wgpcore.presentation import LIVERIES,RESOLUTIONS
from wgpcore.car_detail import detail_faces
from wgpcore.replay import POSE,LapSample
from wgpcore.identity import TEAMS, SHAPES, brand_faces, emblem_edges
from wgpcore.garage import SETTINGS, HELP_PAGES, SPONSORS, aero_flap, close_detail_faces
from wgpcore.tunnel import START,END,CLEARANCE,tunnel_faces
from wgpcore.archive import MAX_BYTES,MAX_FRAMES
from wgpcore.performance import PROFILES, QUALITY
from wgpcore import physics as p, weekend as wk

def main():
    with tempfile.TemporaryDirectory() as tmp:
        profile=w.ProfileSaveManager(Path(tmp)/'profile.json').data
    circuits=[]
    for c in w.CIRCUIT_CATALOG:
        t=w.Track(c); circuits.append({**c,'control_points_xz_m':LAYOUTS[c['id']],'length_m':round(t.total_length,6),'nodes':len(t.points),'elevation_min_m':round(float(min(t.elevations)),6),'elevation_max_m':round(float(max(t.elevations)),6),'aero_zones_m':t.active_aero_zones,'palette':PALETTES[c['id']]})
    data={'release':w.VERSION,'circuits':circuits,'render_modes':['WIREFRAME','GP1 SOLID'],'session_modes':w.WireGPGame.SESSION_MODES,'cameras':w.WireGPGame.CAMERA_NAMES,'lap_options':w.WireGPGame.LAP_OPTIONS,'ai_levels':w.AI_LEVELS,'team_liveries':w.TEAM_LIVERIES,'player_liveries':LIVERIES,'resolutions':RESOLUTIONS,'points':w.F1_POINTS_TABLE,'physics':{k:getattr(p,k) for k in ('REVISION','MASS','G','WHEELBASE','RATIOS','FINAL_DRIVE','WHEEL_RADIUS','IDLE_RPM','SHIFT_UP','SHIFT_DOWN','REDLINE','PEAK_TORQUE','WHEEL_POWER','EFFICIENCY','DRAG_Z','DRAG_X','ERS_CAPACITY','ERS_POWER','REGEN_POWER','KEYBOARD_BRAKE_PRIORITY')},'weekend':{k:getattr(wk,k) for k in ('MODES','COMPOUNDS','COLORS','TYRES','PIT_START','PIT_END','PIT_EDGE','PIT_LANE','PIT_BOX','PIT_LIMIT')},'default_profile':profile,'replay_pose_fields':POSE,'lap_sample_fields':list(LapSample.__dataclass_fields__),'wire_mesh_local_m':{'chassis':w.SHARED_CHASSIS,'accent':w.SHARED_ACCENT,'lod':w.SHARED_LOD,'detail':w.SHARED_DETAIL},'additional_car_faces_example':detail_faces((0,255,255),(255,70,90))}
    data['identity']={'teams':TEAMS,'shapes':SHAPES,'morph_coefficients':{'ARROW':(.78,.91,1.02,.94),'BLADE':(1.12,.86,.92,1.),'SCULPT':(.92,1.04,1.13,.88)},'brand_faces_example':brand_faces((224,29,47),(246,231,214),'ARROW'),'emblem_edges':{s:emblem_edges(s) for s in SHAPES}}
    data['broadcast']={'shot_presets':[(100.,55.,5.,4.8,1),(145.,78.,12.,14.,-1),(70.,40.,3.5,1.65,1)],'director_interval_s':4.}
    data['tunnel']={'circuit':'ADRIATIC','start_m':START,'end_m':END,'clearance_m':CLEARANCE,'sample_m':5.,'light_spacing_m':15.,'faces':tunnel_faces(w.Track(w.CIRCUIT_CATALOG[-1]))}
    data['garage']={'home_items':w.WireGPGame.HOME_ITEMS,'settings':SETTINGS,'help_pages':HELP_PAGES,'team_partners':SPONSORS,'orbit_radius_m':8.6,'orbit_height_m':3.7,'orbit_speed_rad_s':.42,'front_flap_z':aero_flap(False),'front_flap_x':aero_flap(True),'close_faces_example':{shape:close_detail_faces((224,29,47),(246,231,214),shape) for shape in SHAPES},'rim_spokes':5,'rim_phase_rad':'dist_along / 0.34','close_rim_limit_m':40.}
    data['performance']={'profiles':PROFILES,'lod_thresholds_and_tire_segments':QUALITY,'render_scale_choices':['AUTO',1.,.75,.5],'auto_scale_low':.75,'auto_scale_other':1.,'car_frustum_radius_m':4.,'audio_chunk_s':.09,'audio_source_limit':3,'audio_radius_m':85.,'tv_gain':.29,'onboard_rival_gain':.18}
    from wgpcore.environment import CELL,CAR_HALF,SOLID_KINDS
    from dataclasses import asdict
    data['environment']={'cell_m':CELL,'car_half_extents_m':CAR_HALF,'solid_prop_kinds':sorted(SOLID_KINDS),'tree_trunk_factor':.12,'lamp_half_width_m':.14,'marker_factor':.65,'tunnel_half_thickness_m':.16,'tunnel_end_overlap_m':.04,'vertical_filter_m':4.,'restitution':.15,'velocity_damping':.88,'damage_threshold_mps':3.,'damage_factor':2.1,'contact_cooldown_s':.25,'colliders':{c['id']:[asdict(o) for o in w.Track(c).environment.obstacles] for c in w.CIRCUIT_CATALOG}}
    data['adaptive_quality']={'default':False,'ema_alpha':.12,'down_fps':38,'up_fps':54,'down_hold_s':1.5,'up_hold_s':5.,'down_dwell_s':2.,'up_dwell_s':6.,'live_only':True}
    from wgpcore.input_devices import DEFAULT, AXES, BUTTONS
    data['controller']={'default':DEFAULT,'axes':AXES,'buttons':BUTTONS,'setup_rows':w.WireGPGame.CONTROLLER_ROWS,'capture_min_delta':.25,'ambiguous_ratio':.8,'arm_steer_max':.12,'arm_pedal_max':.05,'device_key':'SDL GUID:name[:180]:occurrence','deadzone_choices':[0,.02,.03,.05,.08,.12,.20],'response_exponents':[.5,.75,1.,1.25,1.5,2.,3.]}
    from wgpcore.driving_control import TURN_ENTRY,TURN_YAW,TURN_CREEP
    data['rc5']={'keyboard_default':'ARROWS / AZ','legacy_layout':'WASD / QZ','upshift_alias':'Q','power_turn':{'max_entry_mps':TURN_ENTRY,'min_pedal':.7,'min_steer':.5,'max_lateral_mps':1.5,'yaw_target_rad_s':TURN_YAW,'creep_target_mps':TURN_CREEP,'speed_gain':8.,'yaw_gain':9.},'pit_assist':{'default':True,'decel_mps2':wk.PIT_ASSIST_DECEL,'stop_target_m':wk.PIT_STOP_TARGET,'bay_half_length_m':4.,'stop_threshold_mps':.8,'alignment_cos_min':.8,'tyre_service_s':2.5,'repair_s_per_percent':.045},'clock_max_frame_s':.25}
    from wgpcore import pitlane as pl
    data['pitlane']={k:getattr(pl,k) for k in ('REVISION','ENTRY','SPLIT','MERGE','EXIT','CENTER','HALF','FAST','SERVICE','BOXES','LIMIT','WALL')}
    data['pitlane'].update({'mode':'non-CLASSIC only','service_half_length_m':4.,'service_lateral_tolerance_m':1.1,'wall_height_m':1.2,'wall_half_thickness_m':.20,'garage_offset_m':-26.,'garage_dimensions_m':[10.,21.,6.],'mesh_step_m':10.,'player_box_index':9,'ai_box_rule':'(zero-based index // 2) % 10','entry_commit_signed_range_m':[-500.,-220.],'archive_metadata':'pit_revision (absent = 0)'})
    data['pitlane']['world_geometry']={}
    for c in w.CIRCUIT_CATALOG:
        t=w.Track(c);t.configure_pit('DRY');road,walls,boxes=t.pit_mesh
        data['pitlane']['world_geometry'][c['id']]={'ribbon':road,'wall_faces':walls,'box_corners':boxes,'pit_wall_colliders':[asdict(o) for o in t.environment.obstacles if o.kind=='pit wall']}
    data['powertrain']={'torque_curve_center_rpm':10800.,'torque_curve_width_rpm':6500.,'torque_curve_loss':.22,'torque_curve_floor':.65,'rev_cut_band_rpm':500.,'launch_force_n':8500.,'launch_ramp_start_mps':25.,'launch_ramp_n_per_mps':1400.,'shift_cooldown_s':.18,'manual_cooldown_s':.15,'kickdown_rpm':10400.,'kickdown_min_throttle':.8,'kickdown_min_force_gain':1.05,'downshift_target_max_rpm':12000.,'pace_grip_fraction':.90,'pace_brake_mps2':11.5,'pace_passes':2,'physics_records_key':'revision-1'}
    from wgpcore import circuit_design as cd
    data['circuit_design']={'revision':cd.REVISION,'profile_asphalt_gravel_wall_m':cd.PROFILES,'road_clearance_min_m':11.1,'candidate_clearance_m':11.3,'minimum_candidate_offset_m':11.8,'wall_half_width_m':.17,'wall_height_m':1.05,'fence_height_m':2.3,'pit_exclusion_margin_m':15.,'tunnel_exclusion_margin_m':15.,'surface_mu':{'asphalt':1.65,'kerb':1.32,'asphalt_runoff':1.32,'gravel':.52,'runoff':.70},'surface_extra_drag_n_per_mps':{'asphalt_runoff':5.,'gravel':72.,'runoff':32.},'ai_levels':w.AI_LEVELS,'legacy_ai_indices':w.LEGACY_AI_INDICES,'ai_brake_pass_mps2':8.,'ai_controller_gain':3.2,'digital_steer_gain_reduction':.38,'brake_warning_reaction_s':.35,'brake_warning_decel_mps2':9.,'geometry':{}}
    for c in w.CIRCUIT_CATALOG:
        t=w.Track(c); g=t.safety
        data['circuit_design']['geometry'][c['id']]={'asphalt_edge_m':g.asphalt.tolist(),'gravel_edge_m':g.gravel.tolist(),'walls':[{'node':i,'side':col,'endpoints':pair} for (i,col),pair in g.walls.items()],'ai_target_mps':{str(skill):cd.ai_profile(t,skill).tolist() for skill in (.70,.88,1.,1.10)}}
    data['digital_controls_rc10']={'throttle_rise_release_s_inv':[8.,12.],'brake_rise_release_s_inv':[6.,16.],'clear_released_opposite_pedal':True,'explicit_brake_priority':True,'low_speed_gain_multiplier':1.65,'blend_full_mps':35.,'blend_zero_mps':200/3.6,'center_rate_low_high_s_inv':[10.,5.2],'linear_share_low_high':[.65,.45]}
    data['archive_limits']={'decoded_bytes':MAX_BYTES,'frames':MAX_FRAMES}
    text=f'# WIRE GP v{w.VERSION} — portable reference data\n\nGenerated by `python tools/export_reference.py` from the actual implementation, without touching the user profile. This JSON block can be parsed by a developer or coding agent reconstructing the game. Units: metres, seconds, m/s, radians, joules, RGB 0–255. All coordinates and measured lengths describe fictional tracks. Read [REBUILD](REBUILD.md) for algorithms; these constants alone are not an implementation.\n\n```json\n'+json.dumps(data,indent=2,allow_nan=False)+'\n```\n'
    (ROOT/'REFERENCE_DATA.md').write_text(text,encoding='utf-8')
if __name__=='__main__': main()
