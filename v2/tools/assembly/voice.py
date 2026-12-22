"""Create the chapter audio offline using the project's local Piper model."""
from pathlib import Path
import wave

V = Path(__file__).resolve().parents[2]
work = V / '.work/walkthrough'
# Each spoken cue also becomes a selectable caption.
script = [
    ("Start with the power disconnected", [
        "Here is Dizzy, version two, revision M two. Use these diagrams to plan the harness and a dry fit with your workshop.",
        "Leave the battery and both USB cables unplugged. Keep the motors disabled.",
        "The page numbers match the printable guide. Pause at each connection, and label both ends before moving on."]),
    ("Three separate supplies", [
        "Trace the proposed power path from the protected pack through the main fuse and master switch. The logic converter feeds the two controllers and the music amplifier.",
        "The physical motor stop must interrupt both motor branches. The upper converter serves the head and arms. The leg converter serves the hips and ankles.",
        "Keep the three positive outputs separate. Return motor currents directly to the common ground point. The protection and discharge circuits still need engineering review."]),
    ("Stop at the head connector", [
        "This is the biggest wiring risk. The drawing shows the back of the display board, with USB on the right. The cable plug can look reversed.",
        "The manufacturer gives two different orders for pins four through eight. Do not crimp the plug from this drawing.",
        "Ask the workshop to photograph pin one, identify the board revision, and verify each signal without power. Never try different orders with power on."]),
    ("Trace the thirteen neck leads", [
        "Follow the signal names on the verified board. The first eight conductors belong to the head connector.",
        "The pitch motor has three separate leads. It takes its signal from channel one, power from the upper motor supply, and a motor return.",
        "The last two leads carry the left and right touch signals. Check slack and strain relief through both neck movements."]),
    ("Share the sensor bus", [
        "Follow data from head pin G P I O seventeen, and clock from eighteen. All five modules share those two lines, logic ground, and three point three volt logic.",
        "Check the motion sensor address. It must differ from the clock. Confirm the pull ups and total load on the head regulator.",
        "The separate enable wire goes from sixteen to O E on the servo driver. Verify that it stays high during reset with motor power removed."]),
    ("Match eight motor channels", [
        "Label the joints from the robot's own left and right. Channels zero and one turn and tilt the head. Two and three move the shoulders.",
        "Four and five control the hips. Six and seven control the ankles. The driver supplies the signals. Separate distribution blocks supply motor power.",
        "Verify each actual servo pinout. Insulate unused shoulder feedback wires individually, and never join the two motor supplies through a driver board."]),
    ("Trace the seven inputs", [
        "On the input expander, start with the chest button, then the two crown touch outputs. Configure both touch modules for active low operation.",
        "The arm button and the stop feedback contact are different. The physical stop must still cut power if the software fails.",
        "The last two inputs belong to the soles. Use the normally open contact and common. Check the switches with and without pressure."]),
    ("Keep the speakers separate", [
        "Cross transmit and receive between the head and the body controller. Use the matching ground reference.",
        "Follow the three digital audio lines to the music amplifier. Only the chest speaker goes across its two output terminals. Neither output goes to ground.",
        "The small voice speaker uses the head board's own speaker socket. Keep the two audio paths separate."]),
    ("Review the sense circuit", [
        "This sheet is for the electronics designer. Raw battery voltage must never reach an analog input or the display battery socket.",
        "The proposed divider lowers the signal before the switch. A supervisor opens the path when the sensor supply falls.",
        "The board layout, protection and start up and shut down traces still need a workshop review. Leave this circuit unbuilt until then."]),
    ("01  Frame and hips", [
        "Start the unpowered fit with the spine supported and the bottom pan and clamps removed. Gold blocks represent the two hip motors.",
        "Check each motor from below, then trial fit the two dark clamps. Keep the leads clear of screw holes and rotating parts.",
        "Leave the pan and side covers loose. The animation shows part positions. Actual tool access still needs checking."]),
    ("02  Calves and feet", [
        "Before fitting the shoe, test the ankle motor through the front opening in the calf. Route its leads up through the top.",
        "The small switch goes above the tread boss. Keep the switch wires clear of the ankle and check free travel before closing the sole.",
        "Repeat on the other side. Mark left and right at both ends."]),
    ("03  Electronics and chest", [
        "Trial fit the logic rack on insulating spacers, and face the servo driver toward the rear. The colored blocks are component envelopes.",
        "Plan separate paths for motor wires and sensor leads. Check space for the plugs, stop circuit and battery sensing board.",
        "Locate the talk key and chest speaker behind the front panel. Keep the panel removable until the cables and speaker have been checked."]),
    ("04  Arms and neck", [
        "Match each shoulder motor to its horn before fitting the sleeve. Check the hand key and wrist pin, then repeat on the opposite side.",
        "The yaw motor sits on top of the body. Align the fork and support pivot without forcing the gears.",
        "Reserve the neck passage for the thirteen leads. Leave the caps off until the workshop confirms travel under restraint."]),
    ("05  Display and helmet", [
        "Trial fit the pitch motor, saddle, and pivot. Position the touch modules behind the crown inserts and the voice speaker at the rear vent.",
        "Use an insulating spacer check at each display mount. Check the visible edge, screw tips, microphones and plug clearance.",
        "Leave the head connector unplugged. Keep the mask and trim removable until the connector review and screen tests are complete."]),
    ("06  Rear service access", [
        "Use an inert pack mockup for the rear access check. Keep the rear cover, switch bodies and fuse clear of the insertion path.",
        "Allow space for the liner, straps, cable bends and release tabs. Check that you can remove the cover without pulling live wires.",
        "Test removal in reverse before applying any adhesive. The pan retention and power assembly still need approval."]),
    ("Workshop handoff", [
        "Finish with a wire by wire review. The appendix lists all forty four routes, with labels for the motor and neck leads.",
        "Ask the workshop to record pin one, continuity, polarity, isolation and mechanical fit. Keep the battery out and the motors disabled.",
        "Only after a qualified review should a workshop plan powered tests on a supported rig. This model has not passed physical testing."])
]
if __name__=='__main__':
    from piper import PiperVoice
    from piper.config import SynthesisConfig
    voice = PiperVoice.load(str(V.parent/'models/en_US-lessac-medium.onnx'))
    for i,(_,lines) in enumerate(script,1):
        for j, sentence in enumerate(lines):
            with wave.open(str(work/f'{i}-{j}.wav'),'wb') as dst:
                voice.synthesize_wav(sentence,dst,SynthesisConfig(length_scale=1.02))
        print(i, flush=True)
