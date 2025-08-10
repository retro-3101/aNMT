from dataclasses import dataclass
import numpy as np
import numpy.typing as npt
from typing import Tuple, List
from scipy.signal import argrelextrema
from itertools import batched
from pydantic import validate_call
import matplotlib.pyplot as plt


@validate_call
@dataclass
class agg_data:
    """This class is to store the data for the database in a convenient place, and also help generate the SQL query
    """
    project: str
    subject: str
    action_name: str
    is_left:bool
    chunk:int
    cycle:int
    index_start:int
    index_end:int
    index_flexion_peak:int
    index_abduction_ROM_start:int
    index_abduction_ROM_end:int
    index_adduction_ROM_start:int
    index_adduction_ROM_end:int
    flexion_start: float
    flexion_end: float
    flexion_peak: float
    # flexion_ROM: float
    # extension_ROM: float
    abduction_start:float
    abduction_end:float
    abduction_ROM_start:float
    abduction_ROM_end:float
    adduction_ROM_start:float
    adduction_ROM_end:float
    # abduction_ROM:float
    # adduction_ROM:float
    def get_tuple(self):
        return (
            self.project,
            self.subject,
            self.action_name,
            self.is_left,
            self.chunk,
            self.cycle,
            self.index_start,
            self.index_end,
            self.index_flexion_peak,
            self.index_abduction_ROM_start,
            self.index_abduction_ROM_end,
            self.index_adduction_ROM_start,
            self.index_adduction_ROM_end,
            self.flexion_start,
            self.flexion_end,
            self.flexion_peak,
            self.flexion_peak-self.flexion_start,
            self.flexion_peak-self.flexion_end,
            self.abduction_start,
            self.abduction_end,
            self.abduction_ROM_start,
            self.abduction_ROM_end,
            self.adduction_ROM_start,
            self.adduction_ROM_end,
            self.abduction_ROM_end-self.abduction_ROM_start,
            self.adduction_ROM_start-self.adduction_ROM_end
        )
    def __repr__(self) -> str:
        return f"{self.project}-{self.subject}-{self.action_name}"

def get_cycle_indices(
        short_flexion:npt.NDArray, 
        frame_rate:float,
        debug: bool = False)-> Tuple[npt.NDArray, bool, None | str]:
    """This function, on taking the flexion angles during a "chunk" returns the indices of the cycles

    Args:
        short_flexion (npt.NDArray): Flexion angle in a chunk; data has to be given in a way that flexion means angle is increasing
        frame_rate (float): Just to calculate the peaks and troughs in a reasonable manner

    Returns:
        (npt.NDArray, bool, error): each row has 3 elements indicating the starting index, peak index and ending index. The number of rows indicate the number of cycles in this chunk. the boolean indicates if it starts with a peak or not
    """
    start_angle = short_flexion[0]
    end_angle = short_flexion[-1]

    peaks = argrelextrema(short_flexion, np.greater_equal)[0]
    troughs = argrelextrema(short_flexion, np.less_equal)[0]

    # Finding start and end of cycles with derivatives
    error_angle = 2
    flexion_vel = np.diff(short_flexion)**2
    min_vel = np.max(flexion_vel[:20])*10 #An arbitrary limit on the derivative

    if debug:
        print(f"Min velocity: {min_vel}, starting_angle: {start_angle}")
    for i,val in enumerate(flexion_vel):
        if val< min_vel and np.abs(short_flexion[i] - start_angle)< error_angle:
            continue
        if debug:
            print(f"first point identified nearby :{i}, {val}, {short_flexion[i]}")
        break
    starting = i
    
    min_vel = np.max(flexion_vel[-20:])*10 #Derivative at the end need not be similar to the derivative in the beginning
    for i, val in enumerate(reversed(flexion_vel)):
        if val< min_vel and np.abs(short_flexion[i] - end_angle)< error_angle:
            continue
        break
    ending = len(flexion_vel)-i
    if debug:
        print(f"{starting}, {ending}")
    #Selecting peaks and troughs between the start and end
    inner_peaks =peaks[np.logical_and(starting<peaks, peaks<ending)] 
    inner_troughs =troughs[np.logical_and(starting<troughs, troughs<ending)]

    if len(inner_peaks)==0 or len(inner_troughs)==0:
        return np.array([]), False, "everything_0_error"

    # To ensure that each peak is followed by a trough and vice-versa
    starts_with_peak:bool = inner_peaks[0]<inner_troughs[0]
    if not starts_with_peak:
        # print("WARNING: starts with peak")
        pass
    inner_extrema = []
    i = 0;
    while i < (len(inner_peaks)+ len(inner_troughs)):
        try:
            if (i%2 ==0)^starts_with_peak:
                if i!=0:
                    if inner_extrema[-1]>inner_troughs[i//2]:
                            #There are consecutive troughs because the value hasnt changed (because adjacent troughs can be equal to each other)
                        if inner_troughs[i//2]-1==inner_troughs[i//2-1]:
                            inner_troughs = np.delete(inner_troughs, i//2)
                            continue
                        # print(f"WARNING: ordering of peaks and troughs wrong\npeaks:{inner_peaks}\ntroughs{inner_troughs} {frame_rate//k}")
                        #This shouldnt happen anymore
                        return np.array([]), starts_with_peak, "Order_error"
                inner_extrema.append(inner_troughs[i//2])
            else:
                if i!=0:
                    if inner_extrema[-1]>inner_peaks[i//2]:
                            #There are consecutive peaks because the value hasnt changed (because adjacent peaks can be equal to each other)
                        if inner_peaks[i//2]-1==inner_peaks[i//2-1]:
                            inner_peaks = np.delete(inner_peaks, i//2)
                            continue
                        #This shouldnt happen anymore
                        return np.array([]), starts_with_peak, "Order_error"

                inner_extrema.append(inner_peaks[i//2])
        except IndexError:
            if debug:
                plt.plot(short_flexion)
                plt.scatter(inner_peaks, short_flexion[inner_peaks])
                plt.scatter(inner_troughs, short_flexion[inner_troughs])
                plt.show()
            # This does not happen anymore
            return np.array([]), starts_with_peak, f"Index_error_{len(inner_peaks)}_{len(inner_troughs)}"
        i = i+1
    if debug:
        plt.plot(short_flexion)
        plt.scatter(inner_peaks, short_flexion[inner_peaks])
        plt.scatter(inner_troughs, short_flexion[inner_troughs])
        plt.show()
    outer_extrema = [starting]
    outer_extrema.extend(inner_extrema)
    outer_extrema.append(ending)

    new_outer_extrema_temp= np.array(remove_small_peaks(starting, ending, short_flexion, outer_extrema, amplitude_min=None, debug=debug))
    better_amplitude_limit = np.min(
        np.abs(
            np.diff(short_flexion[new_outer_extrema_temp[3:-3]])
        )
    )/2 #subjective limit
    new_outer_extrema = remove_small_peaks(starting, ending, short_flexion, outer_extrema, amplitude_min=better_amplitude_limit, debug=debug)

    cycles= []
    for i in range((len(new_outer_extrema)-1)//2):
        cycles.append([new_outer_extrema[2*i], new_outer_extrema[2*i+1], new_outer_extrema[2*i+2]])

    cycles_np = np.array(cycles)
    return cycles_np, not starts_with_peak, None

# a has to be far from s and e
def check_indices(a, s, e)->bool:
    """Checks if a is far from s and e; even when they are numpy arrays

    Args:
        a (_type_): angle
        s (_type_): start
        e (_type_): end

    Returns:
        bool: as desc suggests
    """
    return np.logical_and(np.abs(a-s)>5, np.abs(a-e)>5)

def get_chunk_indices(a:npt.NDArray)->Tuple[npt.NDArray, None |str]:
    """Given the entire timeseries knee flexion data, identify the indices in order to divide it into chunks

    Args:
        a (npt.NDArray): knee flexion angle

    Returns:
        npt.NDArray: in rust syntax: [[i16; 2];4] Each row is a chunk, of whose two elements indicate the start and the end
    """
    temp = np.diff(a, n=1)
    sk = 20
    ma = moving_average(temp**2, sk)
    # # if _ma is less than 0.01 we can say that we are in the flat region, from the graph
    # plt.plot(ma)
    # plt.show()

    bool_ma = ma <((np.mean(ma[:20]))*50)

    # coding this in the dumb way rn:
    blank_chunks = []
    unfilled_chunks= []
    for i, val in enumerate(bool_ma):
        if (len(unfilled_chunks)==0 and not val) or (len(unfilled_chunks)==1 and val):
            continue
        unfilled_chunks.append(i+sk)
        if len(unfilled_chunks) == 2:
            if unfilled_chunks[1] - unfilled_chunks[0] <700:
                unfilled_chunks = []
                continue
            blank_chunks.append(unfilled_chunks)
            unfilled_chunks = []
    unfilled_chunks.append(i+sk)
    err = None
    if len(unfilled_chunks)==1:
        # err= "weird_error"
        err=None
    else:
        blank_chunks.append(unfilled_chunks)
    # print(blank_chunks)

    k = 5 # How close I want to get to the end
    ret = []
    for a in blank_chunks:
        t1= a[0]
        t2= a[1]
        val = t2-t1
        val = val//k
        # print(val)
        ret.append(t1+ val+sk)
        ret.append(t2- val+sk)
    ret = np.array(ret[1:-1]) #Removing first and last
    ac_ret =[]
    for s,e in batched(ret, n=2):
        if e-s <2000:
            continue
        ac_ret.append([s,e])
    if len(ac_ret)!=4:
        return np.array(ac_ret), "incorrect_no_chunks"
    return np.array(ac_ret), err

def moving_average(a:np.ndarray, k:int):
    cumsum = np.cumsum(a)
    return (cumsum[k:] - cumsum[:-k])/k

def get_abduction_peaks_troughs(cycle_abduction:npt.NDArray, debug: bool= False):
    """Identifies the locations of the peaks and troughs in the abduction data

    Args:
        cycle_abduction (npt.NDArray): the abduction timeseries data 
        debug (bool, optional): a toggle to debug. Defaults to False.

    Returns:
        Tuple[(uint, uint), (uint, uint)]: ((max_adduction_start_index,max_adduction_end_index), (max_abduction_start_index, max_abduction_end_index))
    """    
    if not debug:
        def p(*args, **kwargs):
            pass
    else:
        def p(*args, **kwargs):
            print(*args, **kwargs)
    abd_start = cycle_abduction[0]
    abd_end = cycle_abduction[-1]
    abd_last_ind = len(cycle_abduction)-1;

    # abd_peaks = argrelextrema(cycle_abduction, np.greater, order=len(cycle_abduction)//20)[0]
    abd_peaks:npt.NDArray[np.int64] | List[int] = argrelextrema(cycle_abduction, np.greater_equal)[0]
    # abd_troughs = argrelextrema(cycle_abduction, np.less, order=len(cycle_abduction)//20)[0]
    abd_troughs:npt.NDArray[np.int64] | List[int]= argrelextrema(cycle_abduction, np.less_equal)[0]


    abd_starts_with_peak = True
    if len(abd_peaks)==0 and len(abd_troughs) ==0:
        # in the rare case that this is _monotonic
        print(f"WARNING: Monotonic abduction angle")
        if abd_start> abd_end:
            abd_peaks =[0]
            abd_troughs = [abd_last_ind]
        else:
            abd_troughs =[0]
            abd_peaks = [abd_last_ind]
            abd_starts_with_peak= False
    else:
        if len(abd_peaks)!=0 and len(abd_troughs) !=0:
            if 0 not in abd_troughs and 0 not in abd_peaks:
                if abd_peaks[0]<abd_troughs[0]:
                    abd_troughs= np.insert(abd_troughs, 0, 0)
                    abd_starts_with_peak= False
                else:
                    abd_peaks= np.insert(abd_peaks, 0, 0)
            else:
                if 0 in abd_troughs:
                    abd_starts_with_peak= False
            if abd_last_ind not in abd_troughs and abd_last_ind not in abd_peaks:
                if abd_peaks[-1] < abd_troughs[-1]:
                    abd_peaks= np.append(abd_peaks, abd_last_ind)
                else:
                    abd_troughs= np.append(abd_troughs,abd_last_ind)
        if len(abd_peaks) == 0:
            # the angle is concave
            abd_peaks = [0, abd_last_ind]
        if len(abd_troughs)==0:
            abd_troughs = [0, abd_last_ind]
            abd_starts_with_peak = False

    #Using competitive programming method to find ROM
    i = 0
    actual_abduction_ROM_start = None #index in trough
    current_abduction_ROM_start = None
    actual_abduction_ROM_end = None #index in peak

    actual_adduction_ROM_start = None #index in peak
    current_adduction_ROM_start = None 
    actual_adduction_ROM_end = None #index in trough

    while i < (len(abd_peaks)+ len(abd_troughs)):
        p(f"{i}:", end="")
        if (i%2 !=0)^abd_starts_with_peak:
            if i>0 and abd_peaks[i//2] == abd_peaks[i//2-1]+1:
                abd_peaks = np.delete(abd_peaks, i//2)
                continue
            p(f"peak, {abd_peaks[i//2]}, val: {cycle_abduction[abd_peaks[i//2]]}")
            #refers to peaks
            if current_adduction_ROM_start is None or cycle_abduction[abd_peaks[i//2]] > cycle_abduction[abd_peaks[current_adduction_ROM_start]]:
                p("Better start for adduction")
                current_adduction_ROM_start = i//2   
            if current_abduction_ROM_start is not None and (actual_abduction_ROM_end is None or actual_abduction_ROM_start is None or (cycle_abduction[abd_peaks[i//2]] - cycle_abduction[abd_troughs[current_abduction_ROM_start]]) > (cycle_abduction[abd_peaks[actual_abduction_ROM_end]] - cycle_abduction[abd_troughs[actual_abduction_ROM_start]])):
                p("Better end for abduction")
                actual_abduction_ROM_end = i//2
                actual_abduction_ROM_start = current_abduction_ROM_start
        else:
            if i>0 and abd_troughs[i//2] == abd_troughs[i//2-1]+1:
                abd_troughs = np.delete(abd_troughs, i//2)
                continue
            p(f"trough, {abd_troughs[i//2]} val: {cycle_abduction[abd_troughs[i//2]]}")
            #refers to troughs
            if current_adduction_ROM_start is not None and (actual_adduction_ROM_start is None or actual_adduction_ROM_end is None or cycle_abduction[abd_peaks[current_adduction_ROM_start]] - cycle_abduction[abd_troughs[i//2]] > cycle_abduction[abd_peaks[actual_adduction_ROM_start]] - cycle_abduction[abd_troughs[actual_adduction_ROM_end]]):
                p("Better end for adduction")
                actual_adduction_ROM_start = current_adduction_ROM_start
                actual_adduction_ROM_end = i//2
            if current_abduction_ROM_start is None or cycle_abduction[abd_troughs[i//2]] < cycle_abduction[abd_troughs[current_abduction_ROM_start]]:
                p("Better start for abduction")
                current_abduction_ROM_start = i//2
        i=i+1
    assert actual_adduction_ROM_start is not None
    assert actual_adduction_ROM_end is not None
    assert actual_abduction_ROM_start is not None
    assert actual_abduction_ROM_end is not None
    return ((abd_peaks[actual_adduction_ROM_start],abd_troughs[actual_adduction_ROM_end]), (abd_troughs[actual_abduction_ROM_start], abd_peaks[actual_abduction_ROM_end]))

def remove_small_peaks(starting:int, ending:int, short_flexion:npt.NDArray, outer_extrema:List[int], amplitude_min: None | float=None, debug: bool=False)-> npt.NDArray | List[int]:
    """Removing the small peaks in the flexion time series data given a set

    Args:
        starting (int): The index to start looking at the data
        ending (int): The index to stop looking at the data
        short_flexion (List[float]): Time series data
        outer_extrema (List[int]): List of all extrema
        amplitude_min (None | float, optional): Amplitudes smaller than this will be purged. Defaults to None.
        debug (bool, optional): debug toggle. Defaults to False.

    Returns:
        npt.NDArray: A trimmed version of outer_extrema without the peaks smaller than amplitude_min
    """    
    outer_extrema_np = np.array(outer_extrema)
    if amplitude_min == None:
        max_amplitude = np.max(short_flexion[outer_extrema_np])- np.min(short_flexion[outer_extrema_np])
        amplitude_min = 0.1 *max_amplitude
    if debug:
        print(f"removing waves whose amplitude is less than {amplitude_min}")
    new_outer_extrema = [starting]
    flag = False;
    skip = False;
    for i,val in enumerate(outer_extrema_np):
        if val <starting:
            continue
        if val> ending:
            continue
        if skip:
            skip = False
            continue
        f_val = short_flexion[val]
        if i==0 or i == len(outer_extrema_np)-1:
            continue
        before = new_outer_extrema[-1]
        f_before = short_flexion[before]
        after = outer_extrema_np[i+1]
        f_after = short_flexion[after]
        if debug:
            print(f"{i}: {val}- [{f_before} {f_val} {f_after}]\n{[int(a) for a in new_outer_extrema]}")
        if (len(new_outer_extrema)==1 and np.abs(f_val-f_before)<0.1):
            continue


        if np.abs(f_before - f_val)> amplitude_min and np.abs(f_after - f_val)> amplitude_min:
            new_outer_extrema.append(val)
            flag = False
            if debug:
                print(f"Adding {val}")
            continue
        if np.abs(f_before - f_val)> amplitude_min and np.abs(f_after - f_val)< amplitude_min:
            flag = True
            new_outer_extrema.append(val)
            if debug:
                print(f"Adding {val} conditionally")
            continue
        if np.abs(f_before - f_val)< amplitude_min and np.abs(f_after - f_val)> amplitude_min:
            if flag:
                new_outer_extrema.pop()
                if debug:
                    print(f"removing last_element")
                flag = False
            else:
                if debug:
                    print("Unreachable?")
                pass
        if np.abs(f_before - f_val)< amplitude_min and np.abs(f_after - f_val)< amplitude_min:
            if np.abs(f_before - f_val) < np.abs(f_after - f_val):
                if debug:
                    print(f"removing last_element")
                if flag:
                    new_outer_extrema.pop()
                    flag = False
            else:
                if debug:
                    print(f"skipping")
                skip = True
    new_outer_extrema.append(ending)
    return new_outer_extrema
